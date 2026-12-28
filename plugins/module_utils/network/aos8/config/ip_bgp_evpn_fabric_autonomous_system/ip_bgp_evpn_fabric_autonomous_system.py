# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_bgp_evpn_fabric_autonomous_system config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.bgp_attribute import (
    Aos8BgpGlobalBase,
)


class IpBgpEvpnFabricAutonomousSystem(Aos8BgpGlobalBase):
    """The aos8_ip_bgp_evpn_fabric_autonomous_system config class"""

    RESOURCE = "ip_bgp_evpn_fabric_autonomous_system"
    OPTION = "autonomous_system"
    KEYWORD = "evpn-fabric-autonomous-system"
    AS_NUMBER = True
