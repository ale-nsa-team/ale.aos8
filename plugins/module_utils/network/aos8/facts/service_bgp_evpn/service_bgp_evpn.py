# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 service_bgp_evpn fact class
"""

from collections import OrderedDict

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_bgp_evpn.service_bgp_evpn import (
    ServiceBgpEvpnArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service import (
    Aos8ServiceFactsBase,
    words,
)


class ServiceBgpEvpnFacts(Aos8ServiceFactsBase):
    """The aos8 service_bgp_evpn fact class"""

    RESOURCE = "service_bgp_evpn"
    ARGSPEC = ServiceBgpEvpnArgs
    WORDS = {
        "bridge-type": "bridge_type",
        "vpn-type": "vpn_type",
        "broadcast": "broadcast",
        "unknown-unicast": "unknown_unicast",
        "unknown-multicast": "unknown_multicast",
    }
    # the longest one first: another one is the start of it
    PROXY_ARP = OrderedDict(
        (
            ("arp-unknown-options unicast-forward", "unicast_forward"),
            ("arp-unknown-options", "arp_unknown_options"),
            ("arp-suppression", "arp_suppression"),
            ("arp-probe", "arp_probe"),
        ),
    )

    def parse(self, data):
        services = self.evpn_services(data)
        for entry in services.values():
            entry.update(words(entry.pop("text"), self.WORDS), bgp_evpn="enable")
            entry.pop("description", None)
            if "vrf_name" in entry:
                entry["vrf"] = entry.pop("vrf_name")
        # AOS leaves out the name of the default VRF, and has its own route map for all the routes
        pattern = (
            r'redist source-vrf (?P<vrf>\S*)\s+(?:all-routes|route-map "?(?P<route_map>[^"\s]+)"?)'
        )
        for entry in self.lines(pattern, data):
            source = {"vrf_name": entry.get("vrf", "default")}
            if entry.get("route_map", "ROUTEMAP_ALLROUTES") != "ROUTEMAP_ALLROUTES":
                source["route_map"] = entry["route_map"]
            if entry["service_id"] in services:
                services[entry["service_id"]].setdefault("redist_source_vrf", []).append(source)
        pattern = r"proxy-arp (?P<option>%s) (?P<value>\S+)" % "|".join(self.PROXY_ARP)
        for entry in self.lines(pattern, data):
            # AOS has a third value for the suppression, which the module does not manage
            if entry["service_id"] in services and entry["value"] != "towards-network":
                options = services[entry["service_id"]].setdefault("proxy_arp", {})
                options[self.PROXY_ARP[entry["option"]]] = entry["value"]
        for keyword, name in (("oism", "oism"), ("igmp-mld-proxy", "igmp_mld_proxy")):
            for entry in self.lines(keyword + r" enable", data):
                if entry["service_id"] in services:
                    services[entry["service_id"]][name] = "enable"
        return [services[number] for number in sorted(services)]
