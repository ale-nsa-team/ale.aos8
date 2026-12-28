# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_bgp_neighbor_ttl_security fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_bgp_neighbor_ttl_security.ip_bgp_neighbor_ttl_security import (
    IpBgpNeighborTtlSecurityArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.bgp_attribute import (
    Aos8BgpNeighborFactsBase,
)


class IpBgpNeighborTtlSecurityFacts(Aos8BgpNeighborFactsBase):
    """The aos8 ip_bgp_neighbor_ttl_security fact class"""

    RESOURCE = "ip_bgp_neighbor_ttl_security"
    ARGSPEC = IpBgpNeighborTtlSecurityArgs
    OPTION = "ttl_security"
    KEYWORD = "ttl-security"
