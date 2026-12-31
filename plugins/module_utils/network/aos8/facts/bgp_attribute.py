# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type
"""
Common parts of the BGP facts
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class Aos8BgpFactsBase(Aos8FactsBase):
    """Reads one BGP attribute of the default VRF from the configuration snapshot"""

    COMMAND = "show configuration snapshot bgp"
    OPTION = None
    KEYWORD = None
    DEFAULT = None
    FLAG = False

    def read(self, text, entry):
        """Add the attribute to the entry when this text sets it."""
        if text != self.KEYWORD and not text.startswith(self.KEYWORD + " "):
            return
        value = text.replace(self.KEYWORD, "", 1).strip().strip('"')
        if self.FLAG:
            entry[self.OPTION] = True
        elif value:
            entry[self.OPTION] = value

    @staticmethod
    def lines(data):
        return [line.strip() for line in data.splitlines() if line.startswith("ip bgp ")]


class Aos8BgpGlobalFactsBase(Aos8BgpFactsBase):
    """An attribute of the BGP of the switch"""

    def parse(self, data):
        entry = {}
        for line in self.lines(data):
            self.read(line.replace("ip bgp ", "", 1), entry)
        if not entry and self.DEFAULT is not None:
            entry[self.OPTION] = self.DEFAULT
        if self.argument_spec["config"]["type"] == "dict":
            return entry
        return [entry] if entry else []


class Aos8BgpNeighborFactsBase(Aos8BgpFactsBase):
    """An attribute of the BGP neighbors"""

    NEIGHBOR = re.compile(r"^ip bgp neighbor (?P<ip_address>\S+) ?(?P<text>.*)$")

    def parse(self, data):
        neighbors = {}
        for match in map(self.NEIGHBOR.match, self.lines(data)):
            if match:
                address = match.group("ip_address")
                entry = neighbors.setdefault(address, {"ip_address": address})
                if match.group("text"):
                    self.read(match.group("text"), entry)
        return [self.complete(entry) for entry in neighbors.values() if self.is_shown(entry)]

    def is_shown(self, entry):
        """Leave out the neighbors without the attribute, unless it has a default value."""
        return self.DEFAULT is not None or self.OPTION in entry

    def complete(self, entry):
        if self.DEFAULT is not None:
            entry.setdefault(self.OPTION, self.DEFAULT)
        return entry
