# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_router_router_id config class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
)


class IpRouterRouterId(Aos8ResourceBase):
    """The aos8_ip_router_router_id config class"""

    RESOURCE = "ip_router_router_id"

    def flatten(self, config):
        return [dict(config)] if config and config.get("router_id") else []

    def item_key(self, item):
        return "router_id"

    def validate(self, item):
        value = item["router_id"]
        parts = value.split(".")
        valid = re.match(r"\d+(\.\d+){3}$", value) and all(int(part) < 256 for part in parts)
        if not valid or value == "0.0.0.0":
            self._module.fail_json(msg="%s is not a valid router ID" % value)

    def set_commands(self, want, have):
        return ["ip router router-id %s" % want["router_id"]]

    def delete_commands(self, have):
        """The router ID goes back to the primary address, the value without configuration"""
        answer = self._connection.get("show ip router-id") or ""
        match = re.search(r"Primary addr\s*=\s*(\d+(?:\.\d+){3})", answer)
        if not match or match.group(1) in ("0.0.0.0", "127.0.0.1"):
            self._module.warn(
                "The switch has no primary address, so the router ID does not change."
            )
            return []
        if match.group(1) == have["router_id"]:
            return []
        return self.set_commands({"router_id": match.group(1)}, have)
