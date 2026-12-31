# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 service_redist_source_vrf fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_redist_source_vrf.service_redist_source_vrf import (
    ServiceRedistSourceVrfArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service import (
    Aos8ServiceFactsBase,
)


class ServiceRedistSourceVrfFacts(Aos8ServiceFactsBase):
    """The aos8 service_redist_source_vrf fact class"""

    RESOURCE = "service_redist_source_vrf"
    ARGSPEC = ServiceRedistSourceVrfArgs
    # what AOS shows for all-routes
    EVERY = "ROUTEMAP_ALLROUTES"

    def parse(self, data):
        entries = []
        # the name of the default VRF is left out
        pattern = r"redist source-vrf (?P<source_vrf>\S*)\s+(?:(?P<all>all-routes)|route-map (?P<route_map>\S+))"
        for entry in self.lines(pattern, data):
            entry.setdefault("source_vrf", "default")
            if entry.pop("all", None) or entry["route_map"] == self.EVERY:
                entry.pop("route_map", None)
                entry["all_routes"] = True
            entries.append(entry)
        return entries
