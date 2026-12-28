# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_bfd_interface fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_bfd_interface.ip_bfd_interface import (
    IpBfdInterfaceArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpBfdInterfaceFacts(Aos8FactsBase):
    """Reads the BFD interfaces of every VRF from the configuration snapshot"""

    RESOURCE = "ip_bfd_interface"
    ARGSPEC = IpBfdInterfaceArgs
    COMMAND = "show configuration snapshot bfd"
    PATTERN = r'(?P<ip_version>ip|ipv6) bfd interface "(?P<if_name>[^"]+)"'

    def parse(self, data):
        interfaces = []
        for entry in self.matches(self.PATTERN, data):
            if entry not in interfaces:
                interfaces.append(entry)
        return interfaces
