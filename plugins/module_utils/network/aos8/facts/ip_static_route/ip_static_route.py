# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_static_route fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_static_route.ip_static_route import (
    IpStaticRouteArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpStaticRouteFacts(Aos8FactsBase):
    """Reads the IPv4 static routes of every VRF from the configuration snapshot"""

    RESOURCE = "ip_static_route"
    ARGSPEC = IpStaticRouteArgs
    COMMAND = "show configuration snapshot ip-routing"

    LINE = re.compile(
        r'^\s*(?:vrf "?(?P<vrf>[^"\s]+)"? )?ip static-route (?P<destination>\S+)'
        r'(?: gateway (?P<gateway>\S+)| interface (?:"(?P<quoted>[^"]+)"|(?P<interface>\S+))| follows (?P<follows>\S+))'
        r"(?P<options>.*)$",
    )

    def parse(self, data):
        return [self._entry(match) for match in map(self.LINE.match, data.splitlines()) if match]

    def _entry(self, match):
        entry = {"destination": match.group("destination"), "null_route": False}
        if match.group("vrf") and match.group("vrf") != "default":
            entry["vrf_name"] = match.group("vrf")
        if match.group("gateway") == "0.0.0.0":
            entry["null_route"] = True
        elif match.group("gateway"):
            entry["gateway"] = match.group("gateway")
        elif match.group("follows"):
            entry["follows"] = match.group("follows")
        else:
            entry["interface"] = match.group("quoted") or match.group("interface")
        name = re.search(r' name "([^"]*)"', match.group("options"))
        options = re.sub(r' name "[^"]*"', "", match.group("options"))
        if name:
            entry["name"] = name.group(1)
        for key in ("metric", "tag"):
            value = re.search(r" %s (\d+)" % key, options)
            if value:
                entry[key] = int(value.group(1))
        return entry
