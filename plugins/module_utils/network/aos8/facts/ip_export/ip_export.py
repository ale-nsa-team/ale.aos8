# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_export fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_export.ip_export import (
    IpExportArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpExportFacts(Aos8FactsBase):
    """Reads the export of every VRF from the configuration snapshot"""

    RESOURCE = "ip_export"
    ARGSPEC = IpExportArgs
    COMMAND = "show configuration snapshot ip-routing"
    PATTERN = (
        r'ip export (?P<every>to-all-vrfs )?(?:all-routes|route-map "?(?P<route_map>[^"\s]+)"?)'
    )

    def parse(self, data):
        exports = []
        for entry in self.matches(self.PATTERN, data):
            kind = "route_map" if entry.get("route_map") else "all_routes"
            entry["export_type"] = ("to_all_vrfs_" if entry.pop("every", None) else "") + kind
            exports.append(entry)
        return exports
