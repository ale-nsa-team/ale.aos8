# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_bgp_neighbor_ebgp_multihop config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.bgp_attribute import (
    Aos8BgpNeighborBase,
)


class IpBgpNeighborEbgpMultihop(Aos8BgpNeighborBase):
    """The aos8_ip_bgp_neighbor_ebgp_multihop config class"""

    RESOURCE = "ip_bgp_neighbor_ebgp_multihop"
    OPTION = "ttl"
    KEYWORD = "ebgp-multihop"
    ALL_HOPS = 255

    def value(self, item):
        # AOS shows no number for the default one
        return item.get("ttl", self.ALL_HOPS) if item else None

    def set_commands(self, want, have):
        if not have and want.get("ttl") is None:
            return ["%s %s" % (self.line(want), self.KEYWORD)]
        return super(IpBgpNeighborEbgpMultihop, self).set_commands(want, have)
