# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

"""
The aos8 ospfv2 fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ospfv2.ospfv2 import (
    OspfV2_Args,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class OspfV2_Facts(Aos8FactsBase):
    """Reads the OSPFv2 configuration of every VRF from the configuration snapshot"""

    RESOURCE = "ospfv2"
    ARGSPEC = OspfV2_Args
    COMMAND = ("show configuration snapshot ospf", "show configuration snapshot ip-routing")

    REDIST = (
        r'ip redist (?P<protocol>\S+) into ospf (?:all-routes|route-map "?(?P<route_map>[^"]+?)"?)'
        r"(?: admin-state (?P<admin_state>\S+))?\s*$"
    )
    # a stub area shows that it has no default metric, an NSSA area shows that it has one
    NO_METRIC = r"no ip ospf area (?P<area_id>\S+) default-metric 0\s*$"
    INTERFACE = re.compile(r'(?:"(?P<name>[^"]+)"|(?P<plain>\S+))(?P<options>.*)$')

    def parse(self, data):
        found = {}
        for entry in self.matches(r"ip (?P<load>load )?ospf(?P<text>.*)$", data):
            vrf = found.setdefault(
                entry.get("vrf_name"),
                {
                    "loaded": False,
                    "config": {"admin_state": "disable"},
                    "areas": {},
                    "interfaces": {},
                },
            )
            vrf["loaded"] = vrf["loaded"] or bool(entry.get("load"))
            self._read(entry.get("text", "").strip(), vrf)
        for entry in self.matches(r"ip router router-id (?P<router_id>\S+)\s*$", data):
            vrf = found.get(entry.get("vrf_name"))
            if vrf:
                vrf["config"]["router_id"] = entry["router_id"]
        for entry in self.matches(self.NO_METRIC, data):
            vrf = found.get(entry.get("vrf_name"))
            if vrf and entry["area_id"] in vrf["areas"]:
                vrf["areas"][entry["area_id"]]["default_metric"] = False
        for entry in self.matches(self.REDIST, data):
            vrf = found.get(entry.pop("vrf_name", None))
            if vrf:
                vrf["config"].setdefault("redistribute", []).append(entry)
        vrfs = dict((name, self._result(vrf)) for name, vrf in found.items() if vrf["loaded"])
        result = vrfs.pop(None, {})
        if vrfs:
            result["vrfs"] = [dict(vrfs[name], vrf=name) for name in sorted(vrfs)]
        return result

    def _read(self, text, vrf):
        keyword, _space, rest = text.partition(" ")
        words = rest.split()
        if keyword in ("admin-state", "bfd-state") and words:
            name, value = (
                ("admin_state", words[0]) if keyword[0] == "a" else ("bfd", words[0] == "enable")
            )
            vrf["config"][name] = value
        elif keyword == "spf-timer":
            spf = vrf["config"].setdefault("timers", {"spf": {}})["spf"]
            spf.update(zip(words[::2], words[1::2]))
        elif keyword == "area" and words:
            area = vrf["areas"].setdefault(words[0], {"area_id": words[0]})
            if words[1:2] in (["type"], ["summary"]):
                area[words[1]] = words[2]
            if words[1:] == ["type", "nssa"]:
                area["default_metric"] = False
            elif words[1:2] == ["default-metric"]:
                area.pop("default_metric", None)
        elif keyword == "interface":
            match = self.INTERFACE.match(rest)
            if match:
                name = match.group("name") or match.group("plain")
                entry = vrf["interfaces"].setdefault(name, {"admin_state": "disable"})
                options = match.group("options").split()
                if options[:1] in (["area"], ["admin-state"]):
                    entry[options[0].replace("-", "_")] = options[1]

    @staticmethod
    def _result(vrf):
        config = vrf["config"]
        for area_id, area in vrf["areas"].items():
            members = [
                {"interface": name, "admin_state": entry["admin_state"]}
                for name, entry in vrf["interfaces"].items()
                if entry.get("area") == area_id
            ]
            if members:
                area["interfaces"] = members
            config.setdefault("areas", []).append(area)
        return config
