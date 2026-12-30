# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 spb_interfaces fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.spb_interfaces.spb_interfaces import (
    SpbInterfacesArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class SpbInterfacesFacts(Aos8FactsBase):
    """Reads the SPB interfaces. AOS groups the ones that have only default values."""

    RESOURCE = "spb_interfaces"
    ARGSPEC = SpbInterfacesArgs
    COMMAND = "show configuration snapshot spb-isis"
    # an entry can start in the middle of a line
    START = re.compile(r"spb isis interface (?=port |linkagg )")
    NUMBERS = {
        "metric": "metric",
        "hello-interval": "hello_interval",
        "hello-multiplier": "hello_multiplier",
        "priority": "priority",
    }

    @staticmethod
    def names(text):
        """Each name of a list of ranges: 1/1/1-3,1/1/8"""
        for part in text.split(","):
            match = re.match(r"(.*?)(\d+)-(\d+)$", part)
            if not match:
                yield part
                continue
            for number in range(int(match.group(2)), int(match.group(3)) + 1):
                yield "%s%d" % (match.group(1), number)

    def parse(self, data):
        interfaces = []
        for line in data.splitlines():
            for text in self.START.split(line)[1:]:
                kind, _space, rest = text.partition(" ")
                names, _space, rest = rest.partition(" ")
                values = {}
                for keyword, name in self.NUMBERS.items():
                    match = re.search(r"\b%s (\d+)" % keyword, rest)
                    if match:
                        values[name] = int(match.group(1))
                match = re.search(r"\btype (p2p|m)", rest)
                if match:
                    values["type"] = "p2p" if match.group(1) == "p2p" else "multi-access"
                if "admin-state disable" in rest:
                    values["admin_state"] = "disable"
                for name in self.names(names.strip()):
                    key = {"port": name} if kind == "port" else {"agg_id": int(name)}
                    interfaces.append(dict(key, **values))
        return interfaces
