# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_service_bgp_evpn_node_type config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8SettingBase,
)


class ServiceBgpEvpnNodeType(Aos8SettingBase):
    """The aos8_service_bgp_evpn_node_type config class"""

    RESOURCE = "service_bgp_evpn_node_type"
    COMMAND = "service bgp-evpn"
    SETTINGS = (("node_type", "node-type"),)
    REPLACE_DEFAULTS = {"node_type": "leaf"}
