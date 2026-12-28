# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_bfd_admin_state fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_bfd_admin_state.ip_bfd_admin_state import (
    IpBfdAdminStateArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpBfdAdminStateFacts(Aos8FactsBase):
    """Reads the setting in the VRF of the task, or in the default VRF. AOS shows it only when enabled."""

    RESOURCE = "ip_bfd_admin_state"
    ARGSPEC = IpBfdAdminStateArgs
    COMMAND = "show configuration snapshot bfd"

    def parse(self, data):
        name = self.task_vrf()
        facts = {"vrf_name": name} if name else {}
        facts["admin_state"] = "disable"
        for entry in self.matches(r"ip bfd admin-state (?P<value>enable|disable)", data):
            if entry.get("vrf_name") == name:
                facts["admin_state"] = entry["value"]
        return facts
