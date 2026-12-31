# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_ospf_interface_area fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_ospf_interface_area.ip_ospf_interface_area import (
    IpOspfInterfaceAreaArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpOspfInterfaceAreaFacts(Aos8FactsBase):
    """Reads the area of the OSPF interfaces of every VRF from the configuration snapshot"""

    RESOURCE = "ip_ospf_interface_area"
    ARGSPEC = IpOspfInterfaceAreaArgs
    COMMAND = "show configuration snapshot ospf"
    PATTERN = r'ip ospf interface "(?P<interface_name>[^"]+)"(?: area (?P<area_id>\S+))?'

    def parse(self, data):
        interfaces = {}
        for entry in self.matches(self.PATTERN, data):
            key = (entry.get("vrf_name"), entry["interface_name"])
            interfaces.setdefault(key, {}).update(entry)
        # an interface without this attribute has nothing to show
        return [entry for entry in interfaces.values() if "area_id" in entry]
