# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_bgp_neighbor_activate_evpn fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_bgp_neighbor_activate_evpn.ip_bgp_neighbor_activate_evpn import (
    IpBgpNeighborActivateEvpnArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.bgp_attribute import (
    Aos8BgpNeighborFactsBase,
)


class IpBgpNeighborActivateEvpnFacts(Aos8BgpNeighborFactsBase):
    """The aos8 ip_bgp_neighbor_activate_evpn fact class"""

    RESOURCE = "ip_bgp_neighbor_activate_evpn"
    ARGSPEC = IpBgpNeighborActivateEvpnArgs
    OPTION = "activate_evpn"
    KEYWORD = "activate-evpn"
    FLAG = True
