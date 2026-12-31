# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 vlan_members_tagged fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.vlan_members_tagged.vlan_members_tagged import (
    VlanMembersTaggedArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class VlanMembersTaggedFacts(Aos8FactsBase):
    """Reads the tagged members of the VLANs from the configuration snapshot"""

    RESOURCE = "vlan_members_tagged"
    ARGSPEC = VlanMembersTaggedArgs
    COMMAND = "show configuration snapshot vlan"

    LINE = re.compile(
        r"^\s*vlan (?P<vlan>\d+)(?:-(?P<vlan_end>\d+))? members "
        r"(?:port (?P<port>[\d/]+[A-Za-z]?)(?:-(?P<port_end>\S+))?|linkagg (?P<agg>\d+)(?:-(?P<agg_end>\d+))?)"
        r" tagged\s*$",
    )

    def parse(self, data):
        objs = []
        for match in map(self.LINE.match, data.splitlines()):
            if not match:
                continue
            entry = {"vlan_id": int(match.group("vlan"))}
            if match.group("vlan_end"):
                entry["vlan_id_range_end"] = int(match.group("vlan_end"))
            if match.group("port"):
                entry.update(member_type="port", port=match.group("port"))
                if match.group("port_end"):
                    entry["port_range_end"] = match.group("port_end")
            else:
                entry.update(member_type="linkagg", agg_id=int(match.group("agg")))
                if match.group("agg_end"):
                    entry["agg_id_range_end"] = int(match.group("agg_end"))
            objs.append(entry)
        return objs
