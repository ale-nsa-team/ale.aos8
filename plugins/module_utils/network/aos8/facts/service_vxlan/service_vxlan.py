# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 service_vxlan fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_vxlan.service_vxlan import (
    ServiceVxlanArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service import (
    Aos8ServiceFactsBase,
    vnid,
    words,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service_bgp_evpn.service_bgp_evpn import (
    ServiceBgpEvpnFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service_bgp_evpn_route_target.service_bgp_evpn_route_target import (
    ServiceBgpEvpnRouteTargetFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service_igmp_mld_proxy.service_igmp_mld_proxy import (
    ServiceIgmpMldProxyFacts,
)


class ServiceVxlanFacts(Aos8ServiceFactsBase):
    """The aos8 service_vxlan fact class"""

    RESOURCE = "service_vxlan"
    ARGSPEC = ServiceVxlanArgs
    # keywords in the order of AOS, with the options of the module
    WORDS = {
        "bgp-evpn": "bgp_evpn",
        "multicast-mode": "multicast_mode",
        "vlan-xlation": "vlan_xlation",
        "remove-ingress-tag": "remove_ingress_tag",
        "vpn-type": "vpn_type",
        "admin-state": "admin_state",
    }

    SETTINGS = (
        "bridge_type",
        "broadcast",
        "unknown_unicast",
        "unknown_multicast",
        "oism",
        "proxy_arp",
        "redist_source_vrf",
    )
    PROXY = ("igmp_proxy", "mld_proxy", "smet_capability", "smet_on_multihome")

    def parse(self, data):
        services = []
        for entry in self.lines(r"vxlan vnid (?P<vxlan_id>\S+)(?P<text>.*)", data):
            entry.update(words(entry.pop("text", ""), self.WORDS), vxlan_id=vnid(entry["vxlan_id"]))
            # AOS shows the administrative state only when it is disabled
            entry.setdefault("admin_state", "enable")
            services.append(entry)
        self._evpn(data, dict((entry["service_id"], entry) for entry in services))
        return services

    def _evpn(self, data, services):
        """Adds the EVPN options, read by the classes of their own modules."""
        for item in ServiceBgpEvpnFacts(self._module).parse(data):
            for name in self.SETTINGS:
                if name in item:
                    services[item["service_id"]][name] = item[name]
        for item in ServiceBgpEvpnRouteTargetFacts(self._module).parse(data):
            if item.get("route_targets"):
                services[item["service_id"]]["route_targets"] = item["route_targets"]
        for item in ServiceIgmpMldProxyFacts(self._module).parse(data):
            options = dict((key, value) for key, value in item.items() if key in self.PROXY)
            if item["service_id"] in services:
                services[item["service_id"]]["igmp_mld_proxy"] = dict(options, enabled=True)
