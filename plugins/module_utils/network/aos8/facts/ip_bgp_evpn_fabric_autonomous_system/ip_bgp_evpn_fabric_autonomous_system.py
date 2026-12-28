# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_bgp_evpn_fabric_autonomous_system fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_bgp_evpn_fabric_autonomous_system.ip_bgp_evpn_fabric_autonomous_system import (
    IpBgpEvpnFabricAutonomousSystemArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.bgp_attribute import (
    Aos8BgpGlobalFactsBase,
)


class IpBgpEvpnFabricAutonomousSystemFacts(Aos8BgpGlobalFactsBase):
    """The aos8 ip_bgp_evpn_fabric_autonomous_system fact class"""

    RESOURCE = "ip_bgp_evpn_fabric_autonomous_system"
    ARGSPEC = IpBgpEvpnFabricAutonomousSystemArgs
    OPTION = "autonomous_system"
    KEYWORD = "evpn-fabric-autonomous-system"
