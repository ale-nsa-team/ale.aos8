# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 route_maps fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.route_maps.route_maps import (
    RouteMapsArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


TYPES = {
    "external type1": "type-1",
    "external type2": "type-2",
    "level1": "level-1",
    "level2": "level-2",
    "level1-2": "level-1-2",
}


class RouteMapsFacts(Aos8FactsBase):
    """Reads the route maps of every VRF"""

    RESOURCE = "route_maps"
    ARGSPEC = RouteMapsArgs
    COMMAND = "show configuration snapshot ip-routing"
    PATTERN = (
        r'ip route-map (?:"(?P<quoted>[^"]+)"|(?P<plain>\S+))(?: sequence-number (?P<sequence>\d+))?'
        r" (?P<kind>action|match|set) (?P<text>.*?)\s*$"
    )
    PREFIX = re.compile(
        r"(?P<prefix>\S+/\d+)(?: redist-control (?P<control>\S+))?(?: (?P<action>permit|deny))?$",
    )

    def parse(self, data):
        maps = {}
        for line in self.matches(self.PATTERN, data):
            key = (line.get("vrf_name"), line.get("quoted") or line["plain"])
            number = int(line.get("sequence", 50))
            entry = maps.setdefault(key, {}).setdefault(
                number, {"sequence": number, "action": "permit"}
            )
            if line["kind"] == "action":
                entry["action"] = line["text"]
                continue
            keyword, _space, value = line["text"].partition(" ")
            read = self._match if line["kind"] == "match" else self._set
            # AOS can write two spaces between the words of an IPv6 line
            value = re.sub(r"  +", " ", value.strip()).replace('"', "")
            read(entry.setdefault(line["kind"], {}), keyword, value)
        return [
            dict(
                {"vrf": vrf} if vrf else {},
                route_map=name,
                entries=[found[x] for x in sorted(found)],
            )
            for (vrf, name), found in maps.items()
        ]

    def _match(self, entry, keyword, value):
        family = "ipv6" if keyword.startswith("ipv6") else "ip"
        if keyword.endswith("-address"):
            address = entry.setdefault(family, {}).setdefault("address", {})
            found = self.PREFIX.match(value)
            if not found:
                address.setdefault("prefix_lists", []).append(value)
                return
            prefix = {"prefix": found.group("prefix"), "action": found.group("action") or "permit"}
            control = found.group("control") or "all-subnets"
            if control == "all-subnets":
                prefix["le"] = 128 if family == "ipv6" else 32
            elif control == "aggregate":
                prefix["aggregate"] = True
            address.setdefault("prefixes", []).append(prefix)
        elif keyword.endswith("-nexthop"):
            hop = entry.setdefault(family, {}).setdefault("next_hop", {})
            found = self.PREFIX.match(value)
            if found:
                prefix = {
                    "prefix": found.group("prefix"),
                    "action": found.group("action") or "permit",
                }
                hop.setdefault("prefixes", []).append(prefix)
            else:
                hop.setdefault("prefix_lists", []).append(value)
        elif keyword.endswith("-interface"):
            name = "ipv6_interfaces" if family == "ipv6" else "interfaces"
            entry.setdefault(name, []).append(value)
        elif keyword == "metric":
            words = value.split()
            metric = {"value": int(words[0])}
            if len(words) > 2 and words[2] != "0":
                metric["deviation"] = int(words[2])
            entry.setdefault("metrics", []).append(metric)
        elif keyword == "route-type":
            entry.setdefault("route_types", []).append(TYPES.get(value, value))
        elif keyword == "protocol":
            entry.setdefault("source_protocol", []).append(value)
        elif keyword == "tag":
            entry.setdefault("tags", []).append(int(value))
        elif keyword == "name":
            entry.setdefault("route_names", []).append(value)

    @staticmethod
    def _set(entry, keyword, value):
        if keyword == "metric":
            words = value.split()
            entry["metric"] = {
                "value": int(words[0]),
                "effect": words[2] if len(words) > 2 else "none",
            }
        elif keyword == "metric-type":
            entry["metric_type"] = TYPES.get(value, value)
        elif keyword in ("tag", "local-preference"):
            entry[keyword.replace("-", "_")] = int(value)
        elif keyword == "community":
            entry["community"] = {"number": value.split()}
        elif keyword == "level":
            entry["level"] = TYPES.get(value, value)
        elif keyword in ("ip-nexthop", "ipv6-nexthop"):
            entry[keyword.split("-")[0]] = {"next_hop": {"address": value}}
