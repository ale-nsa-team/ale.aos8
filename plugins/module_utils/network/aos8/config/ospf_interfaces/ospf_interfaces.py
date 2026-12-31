# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ospf_interfaces config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import dotted_area
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.objects import (
    Aos8ObjectBase,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.ospf import INTERFACE


class OspfInterfaces(Aos8ObjectBase):
    """The aos8_ospf_interfaces config class"""

    RESOURCE = "ospf_interfaces"
    LINE = "ip ospf interface"
    OPTIONS = INTERFACE
    WHILE_DISABLED = ("priority", "hello_interval", "dead_interval")

    def normalize(self, item):
        item = super(OspfInterfaces, self).normalize(item)
        if item.get("area_id") is not None:
            item["area_id"] = dotted_area(item["area_id"])
        return item

    def defaults(self, item):
        return dict(hello_interval=10, dead_interval=40)

    def build_commands(self, state, want, have):
        if state in ("replaced", "overridden"):
            areas = dict((self.item_key(item), item.get("area_id")) for item in have)
            for item in want:
                if areas.get(self.item_key(item)):
                    item.setdefault("area_id", areas[self.item_key(item)])
        return super(OspfInterfaces, self).build_commands(state, want, have)
