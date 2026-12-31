# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_anycast_gateway_mac config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8VrfBase,
    vrf_prefix,
)


class IpAnycastGatewayMac(Aos8VrfBase):
    """The aos8_ip_anycast_gateway_mac config class"""

    RESOURCE = "ip_anycast_gateway_mac"

    def normalize(self, item):
        item = super(IpAnycastGatewayMac, self).normalize(item)
        address = (item.pop("mac_address", None) or "").lower().replace("-", ":")
        kind = item.pop("mac_type", None) or ("manual" if address else None)
        if self.state != "deleted" and (not kind or (kind == "manual") != bool(address)):
            self._module.fail_json(msg="mac_address goes with mac_type manual, and only with it")
        item["mac"] = address or kind
        return item

    def item_key(self, item):
        return item.get("vrf_name")

    def comparable(self, item):
        return item["mac"]

    def set_commands(self, want, have):
        return ["%sip anycast-gateway-mac %s" % (vrf_prefix(want), want["mac"])]

    def delete_commands(self, have):
        return ["%sno ip anycast-gateway-mac" % vrf_prefix(have)]
