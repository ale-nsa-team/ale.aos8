# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_bgp_neighbor_ebgp_multihop fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_bgp_neighbor_ebgp_multihop.ip_bgp_neighbor_ebgp_multihop import (
    IpBgpNeighborEbgpMultihopArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.bgp_attribute import (
    Aos8BgpNeighborFactsBase,
)


class IpBgpNeighborEbgpMultihopFacts(Aos8BgpNeighborFactsBase):
    """The aos8 ip_bgp_neighbor_ebgp_multihop fact class"""

    RESOURCE = "ip_bgp_neighbor_ebgp_multihop"
    ARGSPEC = IpBgpNeighborEbgpMultihopArgs
    OPTION = "ttl"
    KEYWORD = "ebgp-multihop"

    def read(self, text, entry):
        if text.split(" ")[0] == self.KEYWORD:
            entry["multihop"] = True
        super(IpBgpNeighborEbgpMultihopFacts, self).read(text, entry)

    def is_shown(self, entry):
        # AOS shows no number of hops for the default one
        return entry.pop("multihop", False)
