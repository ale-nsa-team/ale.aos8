# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 service_access fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_access.service_access import (
    ServiceAccessArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service import (
    Aos8ServiceFactsBase,
    words,
)


class ServiceAccessFacts(Aos8ServiceFactsBase):
    """The aos8 service_access fact class"""

    RESOURCE = "service_access"
    ARGSPEC = ServiceAccessArgs
    WORDS = {
        "hybrid": "hybrid",
        "vlan-xlation": "vlan_xlation",
        "evpn-ethernet-segment": "evpn_ethernet_segment",
        "esi": "esi",
        "multi-homing": "multi_homing",
    }

    def parse(self, data):
        ports = []
        pattern = r"service access (?:port (?P<port>\S+)|linkagg (?P<agg_id>\d+))(?P<text>.*)"
        for entry in self.matches(pattern, data):
            entry.update(words(entry.pop("text", ""), self.WORDS))
            ports.append(entry)
        return ports
