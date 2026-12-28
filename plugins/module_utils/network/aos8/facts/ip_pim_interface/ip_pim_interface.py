# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_pim_interface fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_pim_interface.ip_pim_interface import (
    IpPimInterfaceArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpPimInterfaceFacts(Aos8FactsBase):
    """Reads the PIM interfaces of every VRF. AOS shows only what differs from the default values."""

    RESOURCE = "ip_pim_interface"
    ARGSPEC = IpPimInterfaceArgs
    COMMAND = "show configuration snapshot ipmr"

    def parse(self, data):
        interfaces = []
        for entry in self.matches(r'ip pim interface "(?P<if_name>[^"]+)"(?P<text>.*)', data):
            text = entry.pop("text", "")
            for name, value in re.findall(r"([a-z-]+) (\d+)", text):
                entry[name.replace("-", "_")] = int(value)
            if text.split()[-1:] == ["stub"]:
                entry["stub"] = True
            interfaces.append(entry)
        return interfaces
