# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_bfd_interface_admin_state fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_bfd_interface_admin_state.ip_bfd_interface_admin_state import (
    IpBfdInterfaceAdminStateArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpBfdInterfaceAdminStateFacts(Aos8FactsBase):
    """Reads the state of the BFD interfaces of every VRF. AOS shows it only when enabled."""

    RESOURCE = "ip_bfd_interface_admin_state"
    ARGSPEC = IpBfdInterfaceAdminStateArgs
    COMMAND = "show configuration snapshot bfd"
    PATTERN = (
        r'(?P<ip_version>ip|ipv6) bfd interface "(?P<if_name>[^"]+)"'
        r"(?: admin-state (?P<admin_state>enable|disable))?"
    )

    def parse(self, data):
        interfaces = {}
        for entry in self.matches(self.PATTERN, data):
            key = (entry.get("vrf_name"), entry["ip_version"], entry["if_name"])
            interfaces.setdefault(key, {"admin_state": "disable"}).update(entry)
        return list(interfaces.values())
