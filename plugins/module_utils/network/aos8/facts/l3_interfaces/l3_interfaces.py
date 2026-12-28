# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

"""
The aos8 l3_interfaces fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.l3_interfaces.l3_interfaces import (
    L3_interfacesArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class L3_interfacesFacts(Aos8FactsBase):
    """Reads the IP interfaces from the configuration snapshot"""

    RESOURCE = "l3_interfaces"
    ARGSPEC = L3_interfacesArgs
    COMMAND = 'show configuration snapshot | grep "ip interface"'

    LINE = re.compile(
        r'^(?:vrf\s+(?P<vrf>\S+)\s+)?ip\s+interface\s+"(?P<name>[^"]+)"\s+address\s+(?P<address>[\d.]+)'
        r"(?:\s+mask\s+(?P<mask>[\d.]+))?(?P<options>.*)$",
    )

    def parse(self, data):
        objs = []
        for line in data.splitlines():
            match = self.LINE.match(line.strip())
            if not match:
                continue
            obj = {"name": match.group("name"), "address": match.group("address")}
            if match.group("vrf"):
                obj["vrf"] = match.group("vrf")
            if match.group("mask"):
                obj["mask"] = match.group("mask")
            self._options(match.group("options"), obj)
            objs.append(obj)
        return objs

    @staticmethod
    def _options(text, obj):
        """What the interface is bound to, and the options that differ from the default values."""
        for kind in ("vlan", "service"):
            match = re.search(r" %s (\d+)" % kind, text)
            if match:
                obj.update(type=kind, port_id=match.group(1))
        match = re.search(r" rtr-port (port|linkagg) (\S+) (tagged|untagged)", text)
        if match:
            kind, name, mode = match.groups()
            obj.update(type="rtr-port", rtr_port={kind: name, "tag_mode": mode})
        match = re.search(r" anycast-gateway-address (\S+)", text)
        if match:
            obj["anycast_gateway_address"] = match.group(1)
        if " admin-state disable" in text:
            obj["admin_state"] = "disable"
        if re.search(r" local-proxy-arp(?= |$)", text) and " no local-proxy-arp" not in text:
            obj["local_proxy_arp"] = True
