# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 service_bgp_evpn_node_type fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_bgp_evpn_node_type.service_bgp_evpn_node_type import (
    ServiceBgpEvpnNodeTypeArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class ServiceBgpEvpnNodeTypeFacts(Aos8FactsBase):
    """Reads the role of the switch. AOS does not show the default one."""

    RESOURCE = "service_bgp_evpn_node_type"
    ARGSPEC = ServiceBgpEvpnNodeTypeArgs
    COMMAND = "show configuration snapshot svcmgr"

    def parse(self, data):
        found = self.matches(r"service bgp-evpn node-type (?P<node_type>\S+)", data)
        return found[0] if found else {"node_type": "leaf"}
