# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_bgp_neighbor_route_reflector_client fact class
"""

from ...argspec.ip_bgp_neighbor_route_reflector_client.ip_bgp_neighbor_route_reflector_client import (
    IpBgpNeighborRouteReflectorClientArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.bgp_attribute import (
    Aos8BgpNeighborFactsBase,
)


class IpBgpNeighborRouteReflectorClientFacts(Aos8BgpNeighborFactsBase):
    """The aos8 ip_bgp_neighbor_route_reflector_client fact class"""

    RESOURCE = "ip_bgp_neighbor_route_reflector_client"
    ARGSPEC = IpBgpNeighborRouteReflectorClientArgs
    OPTION = "route_reflector_client"
    KEYWORD = "route-reflector-client"
    FLAG = True

    def complete(self, entry):
        return {"ip_address": entry["ip_address"]}
