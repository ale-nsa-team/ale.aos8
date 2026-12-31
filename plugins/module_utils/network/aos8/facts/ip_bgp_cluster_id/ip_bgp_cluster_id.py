# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_bgp_cluster_id fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_bgp_cluster_id.ip_bgp_cluster_id import (
    IpBgpClusterIdArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.bgp_attribute import (
    Aos8BgpGlobalFactsBase,
)


class IpBgpClusterIdFacts(Aos8BgpGlobalFactsBase):
    """The aos8 ip_bgp_cluster_id fact class"""

    RESOURCE = "ip_bgp_cluster_id"
    ARGSPEC = IpBgpClusterIdArgs
    OPTION = "ip_address"
    KEYWORD = "cluster-id"
    DEFAULT = "0.0.0.0"
