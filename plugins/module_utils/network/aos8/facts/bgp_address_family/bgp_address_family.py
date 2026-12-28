# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 bgp_address_family fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.bgp_address_family.bgp_address_family import (
    BgpAddressFamilyArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.bgp import COMMAND
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class BgpAddressFamilyFacts(Aos8FactsBase):
    """Reads the EVPN address family and its neighbors, in every VRF"""

    RESOURCE = "bgp_address_family"
    ARGSPEC = BgpAddressFamilyArgs
    COMMAND = COMMAND
    PATTERN = r"ip bgp (?:(?P<family>address-family evpn)|neighbor (?P<neighbor>\S+) activate-evpn)"

    def parse(self, data):
        families = {}
        for entry in self.matches(self.PATTERN, data):
            name = entry.get("vrf_name")
            family = families.setdefault(name, {"afi": "l2vpn", "safi": "evpn", "neighbors": []})
            if name:
                family["vrf"] = name
            if entry.get("neighbor"):
                family["neighbors"].append(
                    {"neighbor_address": entry["neighbor"], "activate": True}
                )
        return {"address_family": list(families.values())} if families else {}
