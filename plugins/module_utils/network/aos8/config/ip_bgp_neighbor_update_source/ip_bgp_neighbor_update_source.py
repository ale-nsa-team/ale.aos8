# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_bgp_neighbor_update_source config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    quote,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.bgp_attribute import (
    Aos8BgpNeighborBase,
)


class IpBgpNeighborUpdateSource(Aos8BgpNeighborBase):
    """The aos8_ip_bgp_neighbor_update_source config class"""

    RESOURCE = "ip_bgp_neighbor_update_source"
    OPTION = "interface_name"
    KEYWORD = "update-source"

    def validate(self, item):
        pass

    def set_commands(self, want, have):
        name = want.get(self.OPTION)
        if name is None:
            return self.removal(want) if have else []
        return ["%s %s %s" % (self.line(want), self.KEYWORD, quote(name))]

    def removal(self, have):
        return ["%s %s" % (self.line(have), self.KEYWORD)]
