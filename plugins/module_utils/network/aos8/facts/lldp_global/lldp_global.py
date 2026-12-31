# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 lldp_global fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.lldp_global.lldp_global import (
    LldpGlobalArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class LldpGlobalFacts(Aos8FactsBase):
    """Reads the LLDP configuration of the switch"""

    RESOURCE = "lldp_global"
    ARGSPEC = LldpGlobalArgs
    COMMAND = "show configuration snapshot lldp"
    NUMBERS = {
        "transmit interval": "timer",
        "transmit hold-multiplier": "hold_multiplier",
        "reinit delay": "reinit",
    }
    TLVS = (
        "management_address",
        "port_description",
        "system_capabilities",
        "system_description",
        "system_name",
        "port_vlan",
        "vlan_name",
    )

    def parse(self, data):
        config, tlvs = {}, {}
        for keyword, value in re.findall(
            r"(?m)^\s*lldp (transmit \S+|reinit delay) (\d+)\s*$", data
        ):
            config[self.NUMBERS[keyword]] = int(value)
        chassis = r"(?m)^\s*lldp nearest-bridge chassis "
        for value in re.findall(chassis + r"lldpdu (\S+)", data):
            config["enabled"] = value != "disable"
        for text in re.findall(chassis + r"tlv (?:management|dot1) (.*)$", data):
            words = text.split()
            for keyword, value in zip(words[::2], words[1::2]):
                name = keyword.replace("-", "_")
                if name in self.TLVS:
                    tlvs[name] = value == "enable"
        if tlvs:
            config["tlv_select"] = tlvs
        return config
