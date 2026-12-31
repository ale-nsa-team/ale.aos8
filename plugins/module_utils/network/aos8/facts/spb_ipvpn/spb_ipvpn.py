# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 spb_ipvpn fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.spb_ipvpn.spb_ipvpn import (
    SpbIpvpnArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class SpbIpvpnFacts(Aos8FactsBase):
    """Reads the binds and the redistributions of the L3 VPNs"""

    RESOURCE = "spb_ipvpn"
    ARGSPEC = SpbIpvpnArgs
    COMMAND = "show configuration snapshot spb-isis"
    # AOS writes the name of a route map without quotes, also when it has a space
    ROUTES = r' (?:all-routes|(?:import-)?route-map "?(?P<route_map>.+?)"?)\s*$'
    BIND = r'(?m)^\s*spb ipvpn bind vrf "?(?P<vrf>[^"\s]+)"? isid (?P<number>\d+) gateway (?P<gateway>\S+)'
    REDIST = (
        r'(?m)^\s*spb ipvpn redist source-(?:vrf "?(?P<vrf>[^"\s]+)"?|isid (?P<isid>\d+))'
        r" destination-isid (?P<number>\d+)"
    )

    def parse(self, data):
        found = {}
        for name, pattern in (("binds", self.BIND), ("redistribute", self.REDIST)):
            for match in re.finditer(pattern + self.ROUTES, data):
                entry = dict((key, value) for key, value in match.groupdict().items() if value)
                family = found.setdefault(int(entry.pop("number")), {"afi": "ipv4"})
                family.setdefault(name, []).append(entry)
        return [{"isid": isid, "address_families": [family]} for isid, family in found.items()]
