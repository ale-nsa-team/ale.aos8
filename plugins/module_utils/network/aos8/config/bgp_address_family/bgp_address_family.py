# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_bgp_address_family config class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.bgp import (
    ACTIVATE,
    AGGREGATE,
    COMMAND,
    DAMPENING,
    EVPN,
    IPV4_NEIGHBOR,
    ROUTE,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    netmask,
    vrf_prefix,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.redistribute import (
    keep_route_maps,
    redistribution,
    redistribution_command,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.options import option_commands


ADDRESS = re.compile(r"(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?!$)|$)){4}$")


class BgpAddressFamily(Aos8ResourceBase):
    """The aos8_bgp_address_family config class

    The configuration is a list of items. EVPN has one for the address family and one for each
    neighbor. IPv4 has one for its options, and one for each neighbor, aggregate, network and
    redistribution.
    """

    RESOURCE = "bgp_address_family"
    KINDS = ("evpn", "options", "neighbor", "aggregate", "network", "redist")
    SAFI = {"ipv4": "unicast", "l2vpn": "evpn"}
    OPTIONS = {"neighbor": IPV4_NEIGHBOR, "aggregate": AGGREGATE, "network": ROUTE}
    LISTS = ("route_map", "prefix_list", "filter_list")
    NO_DAMPENING = (False, " ".join("%s %s" % (n.replace("_", "-"), v) for n, v in DAMPENING))

    def flatten(self, config):
        items = []
        for entry in (config or {}).get("address_family") or []:
            afi = entry["afi"]
            base = {
                "vrf_name": None if entry.get("vrf") == "default" else entry.get("vrf"),
                "afi": afi,
            }
            if entry.get("safi") not in (None, self.SAFI[afi]):
                self._module.fail_json(msg="safi is %s with afi %s" % (self.SAFI[afi], afi))
            family = self._evpn(entry) if afi == "l2vpn" else self._ipv4(entry)
            items.extend(dict(item, **base) for item in family)
        return items

    def _evpn(self, entry):
        neighbors = entry.get("neighbors") or []
        given = set(entry) - set(("afi", "safi", "vrf", "neighbors"))
        for neighbor in neighbors:
            given.update(set(neighbor) - set(("neighbor_address", "activate")))
        if given:
            self._module.fail_json(msg="%s: only with afi ipv4" % ", ".join(sorted(given)))
        yield {"kind": "evpn", "name": None, "active": True}
        for neighbor in neighbors:
            active = neighbor.get("activate") is not False
            yield {"kind": "evpn", "name": neighbor["neighbor_address"], "active": active}

    def _ipv4(self, entry):
        item = {"kind": "options", "name": None}
        if "maximum_paths" in entry:
            item["maximum_paths"] = entry["maximum_paths"]
        if "dampening" in entry:
            item["dampening"] = self._dampening(entry["dampening"])
        yield item
        for neighbor in entry.get("neighbors") or []:
            values = dict(neighbor, kind="neighbor", name=neighbor["neighbor_address"])
            for option in self.LISTS:
                for way, name in (values.pop(option, None) or {}).items():
                    values["%s_%s" % (option, way)] = name
            yield values
        for kind, option in (("aggregate", "aggregate_address"), ("network", "networks")):
            for route in entry.get(option) or []:
                yield dict(route, kind=kind, name=route["prefix"])
        for route in entry.get("redistribute") or []:
            yield dict(route, kind="redist", name=(route["protocol"], route.get("route_map")))

    @staticmethod
    def _dampening(values):
        """If the dampening is enabled, and its values in the words of AOS."""
        words = [
            "%s %s" % (name.replace("_", "-"), values.get(name, default))
            for name, default in DAMPENING
        ]
        return (values.get("set") is not False, " ".join(words))

    def item_key(self, item):
        return (item["vrf_name"], item["afi"], item["kind"], item["name"])

    def item_scope(self, item):
        return (item["vrf_name"], item["afi"])

    def order(self, item):
        if item["kind"] == "evpn" and item["name"]:
            return 1
        return self.KINDS.index(item["kind"])

    def comparable(self, item):
        if item["kind"] == "evpn":
            return item["active"]
        if item["kind"] == "options":
            return (bool(item.get("maximum_paths")), item.get("dampening") or self.NO_DAMPENING)
        if item["kind"] == "redist":
            return item.get("admin_state", "enable")
        return dict((option.name, option.value(item)) for option in self.OPTIONS[item["kind"]])

    def matches_delete(self, want, have):
        return self.item_scope(want) == self.item_scope(have)

    def validate(self, item):
        for name, value in item.items():
            if name.endswith("bound") and " " in value:
                # the name of a policy is one word here
                self._module.fail_json(msg="%s: the name %s has a space" % (name, value))
        if item["kind"] not in ("aggregate", "network"):
            return
        address, _slash, length = item["name"].partition("/")
        if not ADDRESS.match(address) or not netmask(length):
            self._module.fail_json(msg="%s is not a prefix, as in 203.0.113.0/24" % item["name"])

    def build_commands(self, state, want, have):
        if self.state not in ("rendered", "deleted") and not self._module.check_mode:
            self._check_neighbors(want)
        known = [self.item_key(item) for item in have]
        for item in want:
            if item["kind"] in ("aggregate", "network"):
                if state != "merged" or self.item_key(item) not in known:
                    # as with the other vendors, a network that is given is announced
                    item.setdefault("admin_state", "enable")
        return super(BgpAddressFamily, self).build_commands(state, want, have)

    def _check_neighbors(self, want):
        # the neighbor must exist before its attributes are set
        snapshot = self._connection.get(COMMAND) or ""
        for item in want:
            line = r"(?m)^\s*%sip bgp neighbor %s\s*$"
            if (
                item["kind"] in ("evpn", "neighbor")
                and item["name"]
                and not re.search(line % (vrf_prefix(item), re.escape(item["name"])), snapshot)
            ):
                self._module.fail_json(msg="BGP neighbor %s does not exist" % item["name"])

    def _line(self, item):
        line = "%sip bgp" % vrf_prefix(item)
        if item["kind"] in ("evpn", "neighbor"):
            return "%s neighbor %s" % (line, item["name"]) if item["name"] else line
        address, _slash, length = item["name"].partition("/")
        keyword = "network" if item["kind"] == "network" else "aggregate-address"
        return "%s %s %s %s" % (line, keyword, address, netmask(length))

    def _switch_evpn(self, item, active):
        option = ACTIVATE if item["name"] else EVPN
        return option.command(self._line(item), active)

    def set_commands(self, want, have):
        if want["kind"] == "evpn":
            if not have and not want["active"]:
                return []
            return [self._switch_evpn(want, want["active"])]
        if want["kind"] == "options":
            return self._option_commands(want, have or {})
        if want["kind"] == "redist":
            return [redistribution_command(want, "bgp")]
        line = self._line(want)
        create = [] if have or want["kind"] == "neighbor" else [line]
        return create + option_commands(self.OPTIONS[want["kind"]], line, want, have)

    def _option_commands(self, want, have):
        prefix = vrf_prefix(want)
        commands = []
        paths = bool(want.get("maximum_paths"))
        if paths != bool(have.get("maximum_paths")):
            commands.append("%s%sip bgp maximum-paths" % (prefix, "" if paths else "no "))
        enabled, values = want.get("dampening") or self.NO_DAMPENING
        was_enabled, old_values = have.get("dampening") or self.NO_DAMPENING
        change = values != old_values
        # AOS changes the values only while the dampening is disabled
        if was_enabled and (change or not enabled):
            commands.append("%sno ip bgp dampening" % prefix)
        if change:
            commands.append("%sip bgp dampening %s" % (prefix, values))
        if enabled and (change or not was_enabled):
            commands.append("%sip bgp dampening" % prefix)
        return commands

    def delete_commands(self, have):
        if have["kind"] == "evpn":
            return [self._switch_evpn(have, False)]
        if have["kind"] == "options":
            return self._option_commands(dict(vrf_name=have["vrf_name"]), have)
        if have["kind"] == "redist":
            return [redistribution(have, "bgp", "no ")]
        line = self._line(have)
        if have["kind"] == "neighbor":
            return option_commands(IPV4_NEIGHBOR, line, {}, have)
        return ["%sno %s" % (vrf_prefix(have), self._line(dict(have, vrf_name=None)))]

    def finalize(self, commands, want, have):
        return keep_route_maps(commands, have, "bgp")
