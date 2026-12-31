# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_bfd_interface config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8VrfBase,
    quote,
    vrf_prefix,
)


class IpBfdInterface(Aos8VrfBase):
    """The aos8_ip_bfd_interface config class"""

    RESOURCE = "ip_bfd_interface"

    def item_key(self, item):
        return (item.get("vrf_name"), item.get("ip_version", "ip"), item["if_name"])

    def _command(self, item, remove=""):
        values = (vrf_prefix(item), remove, item.get("ip_version", "ip"), quote(item["if_name"]))
        return ["%s%s%s bfd interface %s" % values]

    def set_commands(self, want, have):
        return self._command(want)

    def delete_commands(self, have):
        return self._command(have, "no ")
