# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_ospf_interface_area config class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8AttributeBase,
    dotted_area,
    quote,
    vrf_prefix,
)


class IpOspfInterfaceArea(Aos8AttributeBase):
    """The aos8_ip_ospf_interface_area config class"""

    RESOURCE = "ip_ospf_interface_area"
    COMMAND = "ospf interface"
    ATTRIBUTE = "area_id"
    DEFAULT = None

    def attribute(self, item):
        return "area %s" % item["area_id"]

    def normalize(self, item):
        item = super(IpOspfInterfaceArea, self).normalize(item)
        if item.get("area_id") is not None:
            item["area_id"] = dotted_area(item["area_id"])
        return item

    def delete_commands(self, have):
        """The interface is created again without its area.

        AOS has no other way to remove the area. The other settings of the interface are the
        lines of the configuration, and it is enabled last.
        """
        line = "%sip ospf interface %s" % (vrf_prefix(have), quote(have["interface_name"]))
        snapshot = self._connection.get("show configuration snapshot ospf") or ""
        settings = [
            text.strip()
            for text in snapshot.splitlines()
            if text.strip().startswith(line + " ") and not text.strip().startswith(line + " area ")
        ]
        settings.sort(key=lambda text: text.startswith(line + " admin-state "))
        remove = "%sno ip ospf interface %s" % (vrf_prefix(have), quote(have["interface_name"]))
        return [remove, line] + settings

    def display(self, commands):
        return [re.sub(r"(-key |key )\S+$", r"\1********", command) for command in commands]
