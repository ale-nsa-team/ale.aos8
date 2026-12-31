# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 vrf_address_family fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.vrf_address_family.vrf_address_family import (
    VrfAddressFamilyArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class VrfAddressFamilyFacts(Aos8FactsBase):
    """Reads the imports and the export of every VRF"""

    RESOURCE = "vrf_address_family"
    ARGSPEC = VrfAddressFamilyArgs
    COMMAND = "show configuration snapshot ip-routing"
    PATTERN = (
        r"ip (?P<kind>export|import)(?P<every> to-all-vrfs)?(?: (?P<type>vrf|evi|isid) (?P<source>\S+))?"
        r" (?:all-routes|route-map (?P<route_map>\S+))"
    )

    def parse(self, data):
        vrfs = {}
        # AOS writes some names between quotes
        for entry in self.matches(self.PATTERN, re.sub(r'"(\S+)"', r"\1", data)):
            name = entry.get("vrf_name", "default")
            family = vrfs.setdefault(name, {"afi": "ipv4"})
            value = {"route_map": entry["route_map"]} if entry.get("route_map") else {}
            if entry["kind"] == "export":
                family["export"] = dict(value, to_all_vrfs=bool(entry.get("every")))
            elif entry.get("type"):
                family.setdefault("import", []).append(
                    dict(value, **{entry["type"]: entry["source"]})
                )
        for entry in self.matches(r"ip route-pref import (?P<distance>\d+)", data):
            family = vrfs.setdefault(entry.get("vrf_name", "default"), {"afi": "ipv4"})
            family["distance"] = int(entry["distance"])
        return [{"name": name, "address_families": [family]} for name, family in vrfs.items()]
