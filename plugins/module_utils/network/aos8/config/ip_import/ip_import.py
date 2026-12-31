# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_import config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    vrf_prefix,
)


class IpImport(Aos8ResourceBase):
    """The aos8_ip_import config class"""

    RESOURCE = "ip_import"

    def normalize(self, item):
        item = dict(item)
        if item.get("dest_vrf_name") == "default":
            del item["dest_vrf_name"]
        source = item["source_type"]
        if source == "vrf" and item.pop("src_vrf_default", False):
            item["src_vrf_name"] = "default"
        option = "src_vrf_name" if source == "vrf" else source
        if item.get(option) is None:
            self._module.fail_json(msg="%s is needed when source_type is %s" % (option, source))
        if item.get("all_routes") and item.get("route_map"):
            self._module.fail_json(msg="all_routes and route_map are mutually exclusive")
        item["source"] = "%s %s" % (source, item[option])
        return item

    def item_key(self, item):
        return (item.get("dest_vrf_name"), item["source"])

    def comparable(self, item):
        return item.get("route_map")

    def validate(self, item):
        if not item.get("all_routes") and not item.get("route_map"):
            self._module.fail_json(
                msg="import from %s needs all_routes or route_map" % item["source"]
            )

    def build_commands(self, state, want, have):
        if state == "merged":
            # one of the two ways replaces the other
            for item in want:
                for new, old in (("route_map", "all_routes"), ("all_routes", "route_map")):
                    if item.get(new):
                        item[old] = None
        return super(IpImport, self).build_commands(state, want, have)

    def _command(self, item, remove=""):
        prefix = vrf_prefix({"vrf_name": item.get("dest_vrf_name")})
        return "%s%sip import %s" % (prefix, remove, item["source"])

    def set_commands(self, want, have):
        routes = "route-map %s" % want["route_map"] if want.get("route_map") else "all-routes"
        commands = self.delete_commands(have) if have else []
        return commands + ["%s %s" % (self._command(want), routes)]

    def delete_commands(self, have):
        return [self._command(have, "no ")]
