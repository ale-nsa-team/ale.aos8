# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_linkagg_static_agg_size config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.linkagg import (
    Aos8LinkaggGroupBase,
)


class LinkaggStaticAggSize(Aos8LinkaggGroupBase):
    """The aos8_linkagg_static_agg_size config class"""

    RESOURCE = "linkagg_static_agg_size"
    KIND = "static agg"
    ATTRIBUTES = (("name", "name"),)

    def _create(self, item):
        # AOS refuses the hash after the state: both go in the order of the snapshot
        command = "%s size %s" % (self.line(item), item["size"])
        for option, keyword in (("hash", "hash"), ("admin_state", "admin-state")):
            if item.get(option) is not None:
                command += " %s %s" % (keyword, item[option])
        return [command] + self.attribute_commands(
            {"agg_id": item["agg_id"], "name": item.get("name")}, {}
        )
