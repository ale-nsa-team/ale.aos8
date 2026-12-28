# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_service_redist_source_vrf config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service import (
    Aos8ServiceBase,
)


class ServiceRedistSourceVrf(Aos8ServiceBase):
    """The aos8_service_redist_source_vrf config class"""

    RESOURCE = "service_redist_source_vrf"

    def item_key(self, item):
        return (item["service_id"], item["source_vrf"])

    def comparable(self, item):
        return item.get("route_map")

    def validate(self, item):
        if bool(item.get("all_routes")) == bool(item.get("route_map")):
            self._module.fail_json(
                msg="service %s needs either all_routes or route_map for the VRF %s"
                % (item["service_id"], item["source_vrf"]),
            )

    def build_commands(self, state, want, have):
        if state == "merged":
            # one of the two ways replaces the other
            for item in want:
                for new, old in (("route_map", "all_routes"), ("all_routes", "route_map")):
                    if item.get(new):
                        item.setdefault(old, None)
        return super(ServiceRedistSourceVrf, self).build_commands(state, want, have)

    def set_commands(self, want, have):
        removed = self.delete_commands(have) if have else []
        if not want.get("route_map") and self.own_vrf(want, want["source_vrf"]):
            # this is what the switch does without an entry
            return removed
        routes = "route-map %s" % want["route_map"] if want.get("route_map") else "all-routes"
        text = " redist source-vrf %s %s" % (want["source_vrf"], routes)
        return removed + [self.command(want, text)]

    def delete_commands(self, have):
        return [self.command(have, " redist source-vrf %s" % have["source_vrf"], remove=True)]
