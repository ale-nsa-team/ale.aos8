# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_load_ospf config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
)


class IpLoadOspf(Aos8ResourceBase):
    """The aos8_ip_load_ospf config class"""

    RESOURCE = "ip_load_ospf"

    def flatten(self, config):
        return [dict(config)] if config else []

    def item_key(self, item):
        # the facts hold the VRF of the task only
        return "ospf"

    def is_protected(self, item):
        # AOS has no command to unload a protocol
        return True

    def comparable(self, item):
        return item.get("enabled", True)

    def set_commands(self, want, have):
        if not want.get("enabled", True):
            if have and have.get("enabled"):
                self._module.fail_json(msg="OSPF is loaded and AOS cannot unload it")
            return []
        name = want.get("vrf_name")
        prefix = "vrf %s " % name if name and name != "default" and not want.get("default") else ""
        return [prefix + "ip load ospf"]

    def delete_commands(self, have):
        return []
