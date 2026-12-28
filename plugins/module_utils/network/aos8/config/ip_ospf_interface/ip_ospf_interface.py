# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_ospf_interface config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8VrfBase,
    quote,
    vrf_prefix,
)


class IpOspfInterface(Aos8VrfBase):
    """The aos8_ip_ospf_interface config class"""

    RESOURCE = "ip_ospf_interface"

    def item_key(self, item):
        return (item.get("vrf_name"), item["interface_name"])

    def set_commands(self, want, have):
        return ["%sip ospf interface %s" % (vrf_prefix(want), quote(want["interface_name"]))]

    def delete_commands(self, have):
        return ["%sno ip ospf interface %s" % (vrf_prefix(have), quote(have["interface_name"]))]
