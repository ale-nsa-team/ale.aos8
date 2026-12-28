# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_import fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_import.ip_import import (
    IpImportArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpImportFacts(Aos8FactsBase):
    """Reads the imports of every VRF from the configuration snapshot"""

    RESOURCE = "ip_import"
    ARGSPEC = IpImportArgs
    COMMAND = "show configuration snapshot ip-routing"
    PATTERN = (
        r'ip import (?P<source_type>vrf|evi|isid) "?(?P<source>[^"\s]+)"?'
        r'(?: (?P<all_routes>all-routes)| route-map "?(?P<route_map>[^"\s]+)"?)'
    )

    def parse(self, data):
        return [self._entry(found) for found in self.matches(self.PATTERN, data)]

    def _entry(self, found):
        entry = {"source_type": found["source_type"]}
        if found.get("vrf_name"):
            entry["dest_vrf_name"] = found["vrf_name"]
        if found["source_type"] != "vrf":
            entry[found["source_type"]] = int(found["source"])
        elif found["source"] == "default":
            entry["src_vrf_default"] = True
        else:
            entry["src_vrf_name"] = found["source"]
        if found.get("route_map"):
            entry["route_map"] = found["route_map"]
        else:
            entry["all_routes"] = True
        return entry
