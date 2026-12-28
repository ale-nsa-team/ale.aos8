# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 service_bgp_evpn_route_target fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_bgp_evpn_route_target.service_bgp_evpn_route_target import (
    ServiceBgpEvpnRouteTargetArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service import (
    Aos8ServiceFactsBase,
)


class ServiceBgpEvpnRouteTargetFacts(Aos8ServiceFactsBase):
    """The aos8 service_bgp_evpn_route_target fact class"""

    RESOURCE = "service_bgp_evpn_route_target"
    ARGSPEC = ServiceBgpEvpnRouteTargetArgs

    def parse(self, data):
        services = {}
        for number, entry in self.evpn_services(data).items():
            services[number] = {"service_id": number, "route_target_mode": "auto"}
            if "vrf_name" in entry:
                services[number]["vrf"] = entry["vrf_name"]
        pattern = r"bgp-evpn route-target (?P<direction>both|import|export) (?P<value>\S+)"
        for entry in self.lines(pattern, data):
            service = services.get(entry["service_id"])
            if service:
                service["route_target_mode"] = "manual"
                target = {"direction": entry["direction"], "value": entry["value"]}
                service.setdefault("route_targets", []).append(target)
        return [services[number] for number in sorted(services)]
