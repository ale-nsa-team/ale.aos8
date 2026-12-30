# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 igmp_snooping fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.igmp_snooping.igmp_snooping import (
    IgmpSnoopingArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IgmpSnoopingFacts(Aos8FactsBase):
    """Reads the IGMP snooping settings of the switch and of its VLANs"""

    RESOURCE = "igmp_snooping"
    ARGSPEC = IgmpSnoopingArgs
    COMMAND = "show configuration snapshot ipms"
    STATES = {
        "admin-state": "snooping",
        "querying": "querier",
        "zapping": "fast_leave",
        "proxying": "proxy",
    }
    # option and number of units in one
    NUMBERS = {
        "version": ("version", 1),
        "query-interval": ("query_interval", 1),
        "query-response-interval": ("query_max_response_time", 10),
        "last-member-query-interval": ("last_member_query_interval", 10),
        "robustness": ("robustness_variable", 1),
    }

    def parse(self, data):
        config, vlans = {}, {}
        line = r"(?m)^\s*ip multicast(?: vlan (\d+))? (\S+) (enable|disable|\d+)\s*$"
        for vlan, keyword, value in re.findall(line, data):
            if not vlan:
                if keyword == "admin-state":
                    config["snooping"] = value == "enable"
                continue
            entry = vlans.setdefault(int(vlan), {"vlan_id": int(vlan)})
            if keyword in self.STATES:
                entry[self.STATES[keyword]] = value == "enable"
            elif keyword in self.NUMBERS:
                name, units = self.NUMBERS[keyword]
                entry[name] = int(value) // units
        # a VLAN can have only settings that the module does not manage
        found = [entry for entry in vlans.values() if len(entry) > 1]
        if found:
            config["vlans"] = found
        return config
