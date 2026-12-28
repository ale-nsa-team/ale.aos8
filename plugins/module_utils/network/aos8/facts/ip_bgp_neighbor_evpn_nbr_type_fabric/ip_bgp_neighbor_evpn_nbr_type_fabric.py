# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_bgp_neighbor_evpn_nbr_type_fabric fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_bgp_neighbor_evpn_nbr_type_fabric.ip_bgp_neighbor_evpn_nbr_type_fabric import (
    IpBgpNeighborEvpnNbrTypeFabricArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.bgp_attribute import (
    Aos8BgpNeighborFactsBase,
)


class IpBgpNeighborEvpnNbrTypeFabricFacts(Aos8BgpNeighborFactsBase):
    """The aos8 ip_bgp_neighbor_evpn_nbr_type_fabric fact class"""

    RESOURCE = "ip_bgp_neighbor_evpn_nbr_type_fabric"
    ARGSPEC = IpBgpNeighborEvpnNbrTypeFabricArgs
    OPTION = "evpn_nbr_type_fabric"
    KEYWORD = "evpn-nbr-type-fabric"
    FLAG = True
