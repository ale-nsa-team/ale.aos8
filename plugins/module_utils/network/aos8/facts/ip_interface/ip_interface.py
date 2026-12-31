# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_interface fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_interface.ip_interface import (
    IpInterfaceArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpInterfaceFacts(Aos8FactsBase):
    """Reads the IP interfaces of every VRF from the configuration snapshot"""

    RESOURCE = "ip_interface"
    ARGSPEC = IpInterfaceArgs
    COMMAND = "show configuration snapshot ip"

    LINE = re.compile(
        r'^\s*(?:vrf "?(?P<vrf>[^"\s]+)"? )?ip interface '
        r'(?:"(?P<name>[^"]+)"|(?P<emp>emp)|(?P<master>master emp)|local chassis-id (?P<chassis>\S+))'
        r"(?P<options>(?: .*)?)$",
    )
    VALUES = (
        ("address", r" address (\S+)", str),
        ("vip_address", r" vip-address (\S+)", str),
        ("mask", r" mask (\S+)", str),
        ("admin_state", r" admin-state (enable|disable)", str),
        ("vlan", r" vlan (\d+)", int),
        ("service", r" service (\d+)", int),
        ("mapped_cvlan", r" mapped-cvlan (\d+)", int),
        ("encapsulation", r" (snap|eth2)(?= |$)", str),
        ("ifindex", r" ifindex (\d+)", int),
    )
    SWITCHES = (
        ("forward", "forward"),
        ("local_proxy_arp", "local-proxy-arp"),
        ("primary", "primary"),
    )

    def parse(self, data):
        return [self._entry(match) for match in map(self.LINE.match, data.splitlines()) if match]

    def _entry(self, match):
        entry = {"interface_type": "standard", "if_name": match.group("name")}
        if match.group("emp"):
            entry = {"interface_type": "emp", "if_name": "emp"}
        elif match.group("master"):
            entry = {"interface_type": "master_emp", "if_name": "master emp"}
        elif match.group("chassis"):
            chassis = match.group("chassis")
            entry = {
                "interface_type": "local_chassis",
                "if_name": "local chassis-id %s" % chassis,
                "chassis_id": chassis,
            }
        if match.group("vrf") and match.group("vrf") != "default":
            entry["vrf_name"] = match.group("vrf")
        options = match.group("options")
        for key, pattern, kind in self.VALUES:
            value = re.search(pattern, options)
            if value:
                entry[key] = kind(value.group(1))
        for key, text in self.SWITCHES:
            value = re.search(r" (no )?%s(?= |$)" % text, options)
            if value:
                entry[key] = not value.group(1)
        return entry
