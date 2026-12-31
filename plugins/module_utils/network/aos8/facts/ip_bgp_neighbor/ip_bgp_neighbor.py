# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_bgp_neighbor fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_bgp_neighbor.ip_bgp_neighbor import (
    IpBgpNeighborArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.bgp_attribute import (
    Aos8BgpNeighborFactsBase,
)


class IpBgpNeighborFacts(Aos8BgpNeighborFactsBase):
    """Reads the BGP neighbors of the default VRF from the configuration snapshot"""

    RESOURCE = "ip_bgp_neighbor"
    ARGSPEC = IpBgpNeighborArgs

    def read(self, text, entry):
        """The settings of a neighbor belong to other modules."""

    def is_shown(self, entry):
        return True
