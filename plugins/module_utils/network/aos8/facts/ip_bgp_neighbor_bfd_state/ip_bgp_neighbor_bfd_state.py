# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_bgp_neighbor_bfd_state fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_bgp_neighbor_bfd_state.ip_bgp_neighbor_bfd_state import (
    IpBgpNeighborBfdStateArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.bgp_attribute import (
    Aos8BgpNeighborFactsBase,
)


class IpBgpNeighborBfdStateFacts(Aos8BgpNeighborFactsBase):
    """The aos8 ip_bgp_neighbor_bfd_state fact class"""

    RESOURCE = "ip_bgp_neighbor_bfd_state"
    ARGSPEC = IpBgpNeighborBfdStateArgs
    OPTION = "bfd_state"
    KEYWORD = "bfd-state"
    DEFAULT = "disable"
