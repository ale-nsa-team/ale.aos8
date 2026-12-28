# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_interface_anycast_gateway_address config class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8VrfBase,
    quote,
    vrf_prefix,
)


class IpInterfaceAnycastGatewayAddress(Aos8VrfBase):
    """The aos8_ip_interface_anycast_gateway_address config class"""

    RESOURCE = "ip_interface_anycast_gateway_address"
    COMMAND = "show configuration snapshot ip"

    def item_key(self, item):
        return (item.get("vrf_name"), item["if_name"])

    def comparable(self, item):
        return item.get("anycast_gateway_address")

    def validate(self, item):
        if not item.get("anycast_gateway_address"):
            self._module.fail_json(msg="%s needs anycast_gateway_address" % item["if_name"])

    def build_commands(self, state, want, have):
        if self.state not in ("rendered", "deleted") and not self._module.check_mode:
            self._check_interfaces(want)
        return super(IpInterfaceAnycastGatewayAddress, self).build_commands(state, want, have)

    def _check_interfaces(self, want):
        # the interface must exist before it gets an address
        snapshot = self._connection.get(self.COMMAND) or ""
        for item in want:
            start = r"(?m)^\s*%sip interface %s\s" % (
                vrf_prefix(item),
                re.escape(quote(item["if_name"])),
            )
            line = re.search(start + r".*", snapshot)
            if not line:
                values = (item["if_name"], item.get("vrf_name", "default"))
                self._module.fail_json(msg="IP interface %s does not exist in the VRF %s" % values)
            if " service " not in line.group(0):
                self._module.fail_json(
                    msg="IP interface %s is not bound to a service" % item["if_name"]
                )

    def _command(self, item, remove=""):
        values = (vrf_prefix(item), remove, quote(item["if_name"]))
        return "%s%sip interface %s anycast-gateway-address" % values

    def set_commands(self, want, have):
        return ["%s %s" % (self._command(want), want["anycast_gateway_address"])]

    def delete_commands(self, have):
        return [self._command(have, "no ")]
