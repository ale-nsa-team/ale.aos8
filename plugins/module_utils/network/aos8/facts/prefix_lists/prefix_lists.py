# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 prefix_lists fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.prefix_lists.prefix_lists import (
    PrefixListsArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class PrefixListsFacts(Aos8FactsBase):
    """Reads the prefix lists of every VRF"""

    RESOURCE = "prefix_lists"
    ARGSPEC = PrefixListsArgs
    COMMAND = "show configuration snapshot ip-routing"
    PATTERN = (
        r'(?P<afi>ip|ipv6) access-list (?:"(?P<quoted>[^"]+)"|(?P<plain>\S+))'
        r"(?: address (?P<prefix>\S+)(?: action (?P<action>\S+))?(?: redist-control +(?P<control>\S+))?)?\s*$"
    )
    FAMILIES = {"ip": ("ipv4", 32), "ipv6": ("ipv6", 128)}

    def parse(self, data):
        families = {}
        for line in self.matches(self.PATTERN, data):
            afi, longest = self.FAMILIES[line["afi"]]
            lists = families.setdefault((line.get("vrf_name"), afi), {})
            entries = lists.setdefault(line.get("quoted") or line["plain"], [])
            if not line.get("prefix"):
                continue
            entry = {"prefix": line["prefix"], "action": line.get("action", "permit")}
            control = line.get("control", "all-subnets")
            if control == "all-subnets":
                entry["le"] = longest
            elif control == "aggregate":
                entry["aggregate"] = True
            entries.append(entry)
        return [
            dict(
                {"vrf": vrf} if vrf else {},
                afi=afi,
                prefix_lists=[
                    dict({"entries": entries} if entries else {}, name=name)
                    for name, entries in lists.items()
                ],
            )
            for (vrf, afi), lists in families.items()
        ]
