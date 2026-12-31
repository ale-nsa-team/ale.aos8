# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_export config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8VrfBase,
    vrf_prefix,
)


class IpExport(Aos8VrfBase):
    """The aos8_ip_export config class"""

    RESOURCE = "ip_export"

    def item_key(self, item):
        return item.get("vrf_name")

    def comparable(self, item):
        kind = item.get("export_type")
        return (kind, item.get("route_map") if kind and kind.endswith("route_map") else None)

    def validate(self, item):
        kind, route_map = self.comparable(item)
        if not kind:
            self._module.fail_json(msg="export_type is needed")
        if kind.endswith("route_map") and not route_map:
            self._module.fail_json(msg="route_map is needed when export_type is %s" % kind)

    def set_commands(self, want, have):
        kind, route_map = self.comparable(want)
        command = "%sip export " % vrf_prefix(want)
        if kind.startswith("to_all_vrfs"):
            command += "to-all-vrfs "
        command += "route-map %s" % route_map if route_map else "all-routes"
        return (self.delete_commands(have) if have else []) + [command]

    def delete_commands(self, have):
        return ["%sno ip export" % vrf_prefix(have)]
