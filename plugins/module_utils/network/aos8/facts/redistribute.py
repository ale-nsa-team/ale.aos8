# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
"""
The router ID and the redistribution of routes, for OSPF and BGP
"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type


from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase

ROUTING = "show configuration snapshot ip-routing"

REDISTRIBUTION = (
    r'ip redist (?P<protocol>\S+) into %s (?:all-routes|route-map "?(?P<route_map>[^"]+?)"?)'
    r"(?: admin-state (?P<admin_state>\S+))?\s*$"
)


def read_router_ids(data, found):
    """Add the router ID to the configuration of each VRF that is found."""
    for entry in Aos8FactsBase.matches(r"ip router router-id (?P<router_id>\S+)\s*$", data):
        config = found.get(entry.get("vrf_name"))
        if config is not None:
            config["router_id"] = entry["router_id"]


def read_redistribution(data, into):
    """The redistributions of each VRF."""
    found = {}
    for entry in Aos8FactsBase.matches(REDISTRIBUTION % into, data):
        found.setdefault(entry.pop("vrf_name", None), []).append(entry)
    return found
