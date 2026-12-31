# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_ospf_area fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_ospf_area.ip_ospf_area import (
    IpOspfAreaArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpOspfAreaFacts(Aos8FactsBase):
    """Reads the OSPF areas of every VRF from the configuration snapshot"""

    RESOURCE = "ip_ospf_area"
    ARGSPEC = IpOspfAreaArgs
    COMMAND = "show configuration snapshot ospf"
    PATTERN = (
        r"ip ospf area (?P<area_id>[\d.]+)"
        r"(?: type (?P<type>\w+)| summary (?P<summary>\w+)| default-metric.*)?\s*$"
    )

    def parse(self, data):
        areas = {}
        for entry in self.matches(self.PATTERN, data):
            key = (entry.get("vrf_name"), entry["area_id"])
            areas.setdefault(key, {"type": "normal", "summary": "enable"}).update(entry)
        return list(areas.values())
