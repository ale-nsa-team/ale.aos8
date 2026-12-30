# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 interfaces fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.interfaces.interfaces import (
    InterfacesArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class InterfacesFacts(Aos8FactsBase):
    """Reads the settings of the ports"""

    RESOURCE = "interfaces"
    ARGSPEC = InterfacesArgs
    COMMAND = "show configuration snapshot interface"
    PATTERN = (
        r"interfaces port (?P<port>\S+)"
        r" (?P<keyword>alias|admin-state|speed|duplex|max-frame-size|autoneg) (?P<value>.*?)\s*$"
    )

    def parse(self, data):
        ports = {}
        for line in self.matches(self.PATTERN, data):
            port = ports.setdefault(line["port"], {"name": line["port"]})
            keyword, value = line["keyword"], line.get("value", "").strip('"')
            if keyword == "alias":
                port["description"] = value
            elif keyword == "max-frame-size":
                port["mtu"] = int(value)
            elif keyword in ("admin-state", "autoneg"):
                name = "enabled" if keyword == "admin-state" else "negotiate_auto"
                port[name] = value == "enable"
            else:
                port[keyword] = value
        return list(ports.values())
