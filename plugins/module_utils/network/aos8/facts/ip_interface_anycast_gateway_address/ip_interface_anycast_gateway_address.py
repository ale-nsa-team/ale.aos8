# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_interface_anycast_gateway_address fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_interface_anycast_gateway_address.ip_interface_anycast_gateway_address import (
    IpInterfaceAnycastGatewayAddressArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpInterfaceAnycastGatewayAddressFacts(Aos8FactsBase):
    """Reads the IP interfaces that have an anycast gateway address, in every VRF"""

    RESOURCE = "ip_interface_anycast_gateway_address"
    ARGSPEC = IpInterfaceAnycastGatewayAddressArgs
    COMMAND = "show configuration snapshot ip"
    PATTERN = (
        r'ip interface "(?P<if_name>[^"]+)" .*'
        r"\banycast-gateway-address (?P<anycast_gateway_address>\S+)"
    )

    def parse(self, data):
        return self.matches(self.PATTERN, data)
