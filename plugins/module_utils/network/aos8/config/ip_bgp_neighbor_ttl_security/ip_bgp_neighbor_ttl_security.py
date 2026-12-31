# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_bgp_neighbor_ttl_security config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.bgp_attribute import (
    Aos8BgpNeighborBase,
)


class IpBgpNeighborTtlSecurity(Aos8BgpNeighborBase):
    """The aos8_ip_bgp_neighbor_ttl_security config class"""

    RESOURCE = "ip_bgp_neighbor_ttl_security"
    OPTION = "ttl_security"
    KEYWORD = "ttl-security"

    def removal(self, have):
        return ["%s no %s" % (self.line(have), self.KEYWORD)]
