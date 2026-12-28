# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
"""
Named objects with a list of options, in any VRF
"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type


from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class Aos8ObjectFactsBase(Aos8FactsBase):
    """A subclass gives the start of the lines, and the options of the object."""

    LINE = None
    OPTIONS = ()
    # AOS shows the administrative state only when it is enabled
    SHOWN = {"admin_state": "disable"}

    def parse(self, data):
        found = {}
        for entry in self.matches(self.LINE + r' "(?P<name>[^"]+)"\s*(?P<text>.*)$', data):
            key = (entry.get("vrf_name"), entry["name"])
            item = found.setdefault(key, dict(self.SHOWN, name=entry["name"]))
            if key[0]:
                item["vrf"] = key[0]
            for option in self.OPTIONS:
                option.read(entry.get("text", "").strip(), item)
        return list(found.values())
