# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 bgp_address_family fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.bgp_address_family.bgp_address_family import (
    BgpAddressFamilyArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.bgp import (
    AGGREGATE,
    COMMAND,
    DAMPENING,
    IPV4_NEIGHBOR,
    ROUTE,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.redistribute import (
    ROUTING,
    read_redistribution,
)


class BgpAddressFamilyFacts(Aos8FactsBase):
    """Reads the address families of BGP, in every VRF

    The IPv4 address family always exists: it is returned when something is configured in it.
    """

    RESOURCE = "bgp_address_family"
    ARGSPEC = BgpAddressFamilyArgs
    COMMAND = (COMMAND, ROUTING)
    EVPN = r"ip bgp (?:(?P<family>address-family evpn)|neighbor (?P<neighbor>\S+) activate-evpn)"
    ROUTES = (
        r"ip bgp (?P<kind>network|aggregate-address) (?P<address>\S+) (?P<mask>\S+)(?P<text>.*)$"
    )
    NEIGHBOR = r"(?P<off>no )?ip bgp neighbor (?P<neighbor>\S+) (?P<text>.+)$"
    DAMPENING = r"ip bgp dampening(?P<text>.*)$"

    def parse(self, data):
        evpn, ipv4 = self._evpn(data), self._ipv4(data)
        families = []
        for name in sorted(set(evpn) | set(ipv4), key=lambda name: name or ""):
            for family in (ipv4.get(name), evpn.get(name)):
                if family:
                    families.append(dict(family, vrf=name) if name else family)
        return {"address_family": families} if families else {}

    def _evpn(self, data):
        families = {}
        for entry in self.matches(self.EVPN, data):
            new = {"afi": "l2vpn", "safi": "evpn", "neighbors": []}
            family = families.setdefault(entry.get("vrf_name"), new)
            if entry.get("neighbor"):
                family["neighbors"].append(
                    {"neighbor_address": entry["neighbor"], "activate": True}
                )
        return families

    def _ipv4(self, data):
        families = {}

        def family(entry):
            new = {"afi": "ipv4", "safi": "unicast"}
            return families.setdefault(entry.get("vrf_name"), new)

        for name, entries in read_redistribution(data, "bgp").items():
            family({"vrf_name": name})["redistribute"] = entries
        for entry in self.matches(r"ip bgp maximum-paths\s*$", data):
            family(entry)["maximum_paths"] = True
        for entry in self.matches(self.DAMPENING, data):
            # one line has the values, and another one says that the dampening is enabled
            words = entry.get("text", "").replace("-", "_").split()
            values = family(entry).setdefault("dampening", dict(DAMPENING, set=False))
            values.update(zip(words[::2], words[1::2]) if words else {"set": True})
        for entry in self.matches(self.ROUTES, data):
            kind = "networks" if entry["kind"] == "network" else "aggregate_address"
            bits = "".join(bin(int(part))[2:] for part in entry["mask"].split("."))
            prefix = "%s/%s" % (entry["address"], bits.count("1"))
            routes = family(entry).setdefault(kind, [])
            route = next((route for route in routes if route["prefix"] == prefix), None)
            if not route:
                route = {"prefix": prefix, "admin_state": "disable"}
                routes.append(route)
            for option in ROUTE if kind == "networks" else AGGREGATE:
                option.read(entry.get("text", "").strip(), route)
        for entry in self.matches(self.NEIGHBOR, data):
            values = self._neighbor(entry.get("text", "").strip(), entry.get("off"))
            if not values:
                continue
            neighbors = family(entry).setdefault("neighbors", [])
            address = entry["neighbor"]
            known = [item for item in neighbors if item["neighbor_address"] == address]
            if not known:
                known = [{"neighbor_address": address, "activate": True}]
                neighbors.extend(known)
            for name, value in values.items():
                option, _separator, way = name.rpartition("_")
                if way in ("inbound", "outbound"):
                    known[0].setdefault(option, {})[way] = value
                else:
                    known[0][name] = value
        return families

    @staticmethod
    def _neighbor(text, off):
        """The IPv4 options in one line of a neighbor. AOS shows no ip bgp for what is on by default."""
        values = {}
        for option in IPV4_NEIGHBOR:
            if off and option.flag and text == option.keyword:
                values[option.name] = False
            elif not off:
                option.read(text, values)
        return values
