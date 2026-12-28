# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_ospf_interface fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_ospf_interface.ip_ospf_interface import (
    IpOspfInterfaceArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpOspfInterfaceFacts(Aos8FactsBase):
    """Reads the OSPF interfaces of every VRF from the configuration snapshot"""

    RESOURCE = "ip_ospf_interface"
    ARGSPEC = IpOspfInterfaceArgs
    COMMAND = "show configuration snapshot ospf"

    def parse(self, data):
        interfaces = []
        for entry in self.matches(r'ip ospf interface "(?P<interface_name>[^"]+)"', data):
            if entry not in interfaces:
                interfaces.append(entry)
        return interfaces
