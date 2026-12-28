# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
Common parts of the link aggregation facts
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class Aos8LinkaggFactsBase(Aos8FactsBase):
    """Reads link aggregates, or their ports, from the configuration snapshot"""

    COMMAND = "show configuration snapshot linkagg"
    KIND = None
    ID = "agg_id"
    # option, keyword and type of each attribute that has its own configuration line
    ATTRIBUTES = ()
    LINE = re.compile(r"^\s*(?P<remove>no )?linkagg (?P<kind>\w+ \w+) (?P<id>\S+) (?P<text>.*?)\s*$")

    def parse(self, data):
        items = {}
        for line in data.splitlines():
            match = self.LINE.match(line)
            if match and match.group("kind") == self.KIND:
                name = match.group("id")
                name = int(name) if self.ID == "agg_id" else name
                item = items.setdefault(name, {self.ID: name})
                self.parse_line(item, match.group("text"), bool(match.group("remove")))
        return [item for item in items.values() if self.is_complete(item)]

    def parse_line(self, item, text, remove):
        for option, keyword, kind in self.ATTRIBUTES:
            if text.startswith(keyword + " ") and not remove:
                item[option] = kind(text.replace(keyword, "", 1).strip(' "'))

    def is_complete(self, item):
        """Leave out the items that do not have the attribute of the module."""
        return self.ATTRIBUTES[0][0] in item


class Aos8LinkaggGroupFactsBase(Aos8LinkaggFactsBase):
    """Reads link aggregates, static or dynamic"""

    SIZE = re.compile(r"^size (?P<size>\d+)(?: hash (?P<hash>\S+))? admin-state (?P<admin_state>\w+)")

    def parse_line(self, item, text, remove):
        match = self.SIZE.match(text)
        if match:
            item.update((key, value) for key, value in match.groupdict().items() if value)
            item["size"] = int(item["size"])
        else:
            super(Aos8LinkaggGroupFactsBase, self).parse_line(item, text, remove)

    def is_complete(self, item):
        return "size" in item
