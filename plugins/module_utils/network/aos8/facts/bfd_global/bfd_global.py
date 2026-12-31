# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 bfd_global fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.bfd_global.bfd_global import (
    BfdGlobalArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.bfd import (
    COMMAND,
    GLOBAL,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class BfdGlobalFacts(Aos8FactsBase):
    """Reads BFD in every VRF. AOS shows only what differs from the default values."""

    RESOURCE = "bfd_global"
    ARGSPEC = BfdGlobalArgs
    COMMAND = COMMAND

    def parse(self, data):
        result, vrfs = {"admin_state": "disable"}, {}
        for entry in self.matches(r"ip bfd (?!interface )(?P<text>.+?)\s*$", data):
            name = entry.get("vrf_name")
            config = vrfs.setdefault(name, {"vrf": name}) if name else result
            for option in GLOBAL:
                option.read(entry["text"], config)
        if vrfs:
            result["vrfs"] = [vrfs[name] for name in sorted(vrfs)]
        return result
