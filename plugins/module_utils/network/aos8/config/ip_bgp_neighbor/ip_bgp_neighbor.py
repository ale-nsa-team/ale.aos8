# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_bgp_neighbor config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
)


class IpBgpNeighbor(Aos8ResourceBase):
    """The aos8_ip_bgp_neighbor config class"""

    RESOURCE = "ip_bgp_neighbor"

    def item_key(self, item):
        return item["ip_address"]

    def set_commands(self, want, have):
        return ["ip bgp neighbor %s" % want["ip_address"]]

    def delete_commands(self, have):
        return ["no ip bgp neighbor %s" % have["ip_address"]]
