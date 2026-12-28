# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_ospf_spf_timer fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_ospf_spf_timer.ip_ospf_spf_timer import (
    IpOspfSpfTimerArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpOspfSpfTimerFacts(Aos8FactsBase):
    """Reads the SPF timers in the VRF of the task, or in the default VRF. AOS hides the default values."""

    RESOURCE = "ip_ospf_spf_timer"
    ARGSPEC = IpOspfSpfTimerArgs
    COMMAND = "show configuration snapshot ospf"

    def parse(self, data):
        name = self.task_vrf()
        facts = {"delay": 5, "hold": 10}
        if name:
            facts["vrf_name"] = name
        for entry in self.matches(r"ip ospf spf-timer (?P<timer>delay|hold) (?P<value>\d+)", data):
            if entry.get("vrf_name") == name:
                facts[entry["timer"]] = int(entry["value"])
        return facts
