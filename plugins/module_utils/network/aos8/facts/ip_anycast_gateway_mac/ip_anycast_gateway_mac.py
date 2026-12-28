# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_anycast_gateway_mac fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_anycast_gateway_mac.ip_anycast_gateway_mac import (
    IpAnycastGatewayMacArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpAnycastGatewayMacFacts(Aos8FactsBase):
    """Reads the MAC address of the anycast gateways, in every VRF"""

    RESOURCE = "ip_anycast_gateway_mac"
    ARGSPEC = IpAnycastGatewayMacArgs
    COMMAND = "show configuration snapshot ip"

    def parse(self, data):
        entries = self.matches(r"ip anycast-gateway-mac (?P<mac_type>\S+)", data)
        for entry in entries:
            if entry["mac_type"] != "auto":
                entry.update(mac_type="manual", mac_address=entry["mac_type"])
        return entries
