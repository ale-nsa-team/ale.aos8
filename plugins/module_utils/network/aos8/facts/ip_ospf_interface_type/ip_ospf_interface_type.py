# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_ospf_interface_type fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_ospf_interface_type.ip_ospf_interface_type import (
    IpOspfInterfaceTypeArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpOspfInterfaceTypeFacts(Aos8FactsBase):
    """Reads the type of the OSPF interfaces of every VRF from the configuration snapshot"""

    RESOURCE = "ip_ospf_interface_type"
    ARGSPEC = IpOspfInterfaceTypeArgs
    COMMAND = "show configuration snapshot ospf"
    PATTERN = r'ip ospf interface "(?P<interface_name>[^"]+)"(?: type (?P<interface_type>[\w-]+))?'

    def parse(self, data):
        interfaces = {}
        for entry in self.matches(self.PATTERN, data):
            key = (entry.get("vrf_name"), entry["interface_name"])
            interfaces.setdefault(key, {}).update(entry)
        return [dict({"interface_type": "broadcast"}, **entry) for entry in interfaces.values()]
