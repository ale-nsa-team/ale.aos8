# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
"""
The router ID and the redistribution of routes, for OSPF and BGP
"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type


import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    quote,
    vrf_prefix,
)

ROUTER_ID = re.compile(r"(?!0\.0\.0\.0$)(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?!$)|$)){4}$")


def router_id_command(item):
    return "%sip router router-id %s" % (vrf_prefix(item), item["router_id"])


def check_router_id(module, item):
    if not ROUTER_ID.match(item["router_id"]):
        module.fail_json(msg="router_id %s is not an IPv4 address" % item["router_id"])


def redistribution(item, into, remove=""):
    """The command of one redistribution, without its administrative state."""
    name = item.get("route_map")
    routes = "route-map %s" % quote(name) if name else "all-routes"
    values = (vrf_prefix(item), remove, item["protocol"], into, routes)
    return "%s%sip redist %s into %s %s" % values


def redistribution_command(item, into):
    state = item.get("admin_state", "enable")
    return "%s admin-state %s" % (redistribution(item, into), state)


def keep_route_maps(commands, have, into):
    """The removal for all-routes also removes the route maps of the same protocol."""
    for item in have:
        if item["kind"] != "redist" or item.get("route_map"):
            continue
        line = redistribution(item, into, "no ")
        if line not in commands:
            continue
        others = [
            other
            for other in have
            if other["kind"] == "redist"
            and other.get("route_map")
            and (other["vrf_name"], other["protocol"]) == (item["vrf_name"], item["protocol"])
        ]
        for other in others:
            removal = redistribution(other, into, "no ")
            if removal in commands:
                commands.remove(removal)
            else:
                again = redistribution_command(other, into)
                commands.insert(commands.index(line) + 1, again)
        # what the task adds for this protocol goes after the removal
        start = "%sip redist %s into %s " % (vrf_prefix(item), item["protocol"], into)
        place = commands.index(line)
        added = [text for text in commands[:place] if text.startswith(start)]
        commands = [text for text in commands[:place] if text not in added] + commands[place:]
        commands += [text for text in added if text not in commands]
    return commands
