# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_interface_rtr_port fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_interface_rtr_port.ip_interface_rtr_port import (
    IpInterfaceRtrPortArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpInterfaceRtrPortFacts(Aos8FactsBase):
    """Reads the router ports of every VRF from the configuration snapshot"""

    RESOURCE = "ip_interface_rtr_port"
    ARGSPEC = IpInterfaceRtrPortArgs
    COMMAND = "show configuration snapshot ip"

    LINE = re.compile(
        r'^\s*(?:vrf "?(?P<vrf_name>[^"\s]+)"? )?ip interface "(?P<if_name>[^"]+)"(?P<options> .*)?'
        r" vlan (?P<vlan>\d+) rtr-port (?P<port_type>port|linkagg) (?P<port>\S+) (?P<tag_mode>tagged|untagged)"
        r"(?P<more>.*)$",
    )

    def parse(self, data):
        return [self._entry(match) for match in map(self.LINE.match, data.splitlines()) if match]

    def _entry(self, match):
        entry = dict((key, match.group(key)) for key in ("if_name", "port_type", "tag_mode"))
        entry["vlan"] = int(match.group("vlan"))
        if match.group("vrf_name") and match.group("vrf_name") != "default":
            entry["vrf_name"] = match.group("vrf_name")
        if entry["port_type"] == "port":
            entry["port"] = match.group("port")
        else:
            entry["linkagg"] = int(match.group("port"))
        for key, kind in (("address", str), ("mask", str), ("ifindex", int)):
            value = re.search(
                r" %s (\S+)" % key, (match.group("options") or "") + match.group("more")
            )
            if value:
                entry[key] = kind(value.group(1))
        return entry
