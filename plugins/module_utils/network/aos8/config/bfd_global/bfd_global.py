# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_bfd_global config class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.bfd import GLOBAL
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    vrf_prefix,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.options import option_commands


class BfdGlobal(Aos8ResourceBase):
    """The aos8_bfd_global config class"""

    RESOURCE = "bfd_global"

    def flatten(self, config):
        items = []
        config = config or {}
        for entry in [config] + (config.get("vrfs") or []):
            values = dict(
                (k, v) for k, v in entry.items() if v is not None and k not in ("vrf", "vrfs")
            )
            if values or (self.state == "deleted" and entry.get("vrf")):
                items.append(dict(values, vrf_name=entry.get("vrf")))
        return items

    def item_key(self, item):
        return item["vrf_name"]

    def comparable(self, item):
        return dict((option.name, option.value(item)) for option in GLOBAL)

    def matches_delete(self, want, have):
        return want["vrf_name"] == have["vrf_name"]

    def set_commands(self, want, have):
        return option_commands(GLOBAL, "%sip bfd" % vrf_prefix(want), want, have)

    def delete_commands(self, have):
        return self.set_commands({"vrf_name": have["vrf_name"]}, have)

    def finalize(self, commands, want, have):
        """BFD is disabled before the changes and enabled after them."""

        def step(command):
            found = re.search(r"ip bfd admin-state (enable|disable)$", command)
            return {"disable": 0, "enable": 2}[found.group(1)] if found else 1

        return sorted(commands, key=step)
