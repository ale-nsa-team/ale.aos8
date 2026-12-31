# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 bgp_global fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.bgp_global.bgp_global import (
    BgpGlobalArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.bgp import (
    COMMAND,
    GLOBAL,
    NEIGHBOR,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.redistribute import (
    ROUTING,
    read_router_ids,
)


class BgpGlobalFacts(Aos8FactsBase):
    """Reads BGP and its neighbors, in every VRF, from the configuration snapshot"""

    RESOURCE = "bgp_global"
    ARGSPEC = BgpGlobalArgs
    COMMAND = (COMMAND, ROUTING)

    def parse(self, data):
        found = {}
        for entry in self.matches(r"ip (?:load bgp|bgp (?P<text>.+))", data):
            name = entry.get("vrf_name")
            config = found.setdefault(
                name, {"vrf": name, "neighbors": {}} if name else {"neighbors": {}}
            )
            # AOS shows the administrative states only when they are enabled
            config.setdefault("admin_state", "disable")
            text = entry.get("text", "").strip()
            neighbor = re.match(r"neighbor (\S+)\s*(.*)$", text)
            if not neighbor:
                for option in GLOBAL:
                    option.read(text, config)
                continue
            address, text = neighbor.groups()
            values = config["neighbors"].setdefault(
                address,
                {"neighbor_address": address, "admin_state": "disable"},
            )
            if text == "ebgp-multihop":
                # AOS shows no number for the highest one
                values["ebgp_multihop"] = 255
            for option in NEIGHBOR:
                option.read(text, values)
            if text.startswith("timers "):
                keepalive, holdtime = text.split()[1:3]
                values["timers"] = {"keepalive": keepalive, "holdtime": holdtime}
        read_router_ids(data, found)
        for config in found.values():
            config["neighbors"] = list(config["neighbors"].values())
            for values in config["neighbors"]:
                if values.pop("peer_type", None):
                    values["peer_type"] = "fabric"
        result = found.pop(None, {})
        if found:
            result["vrfs"] = [found[name] for name in sorted(found)]
        return result
