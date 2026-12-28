# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_service_bgp_evpn_route_target config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service import (
    Aos8ServiceBase,
)


class ServiceBgpEvpnRouteTarget(Aos8ServiceBase):
    """The aos8_service_bgp_evpn_route_target config class"""

    RESOURCE = "service_bgp_evpn_route_target"

    def normalize(self, item):
        item = super(ServiceBgpEvpnRouteTarget, self).normalize(item)
        mode, given = item.pop("route_target_mode", None), item.pop("route_targets", None) or []
        item["targets"] = [(target["direction"], target["value"]) for target in given]
        item["mode"] = mode or ("manual" if given else "auto")
        return item

    def comparable(self, item):
        return sorted(item["targets"])

    def validate(self, item):
        manual = item["mode"] == "manual"
        # merged keeps the values of the switch when none is given
        if (item["targets"] and not manual) or (
            manual and not item["targets"] and self.state in ("replaced", "overridden")
        ):
            self._module.fail_json(
                msg="service %s: route_targets goes with route_target_mode manual, and only with it"
                % item["service_id"],
            )

    def build_commands(self, state, want, have):
        if state == "merged":
            found = dict((item["service_id"], item["targets"]) for item in have)
            for item in want:
                if item["mode"] == "manual":
                    old = found.get(item["service_id"], [])
                    item["targets"] = old + [
                        target for target in item["targets"] if target not in old
                    ]
        return super(ServiceBgpEvpnRouteTarget, self).build_commands(state, want, have)

    def set_commands(self, want, have):
        old, text = have["targets"] if have else [], " bgp-evpn route-target %s"
        if not want["targets"]:
            return self.while_disabled(want, [self.command(want, text % "auto")]) if old else []
        commands = [
            self.command(want, text % " ".join(target), remove=True)
            for target in old
            if target not in want["targets"]
        ]
        commands += [
            self.command(want, text % " ".join(target))
            for target in want["targets"]
            if target not in old
        ]
        return self.while_disabled(want, commands)

    def delete_commands(self, have):
        return self.set_commands(dict(have, targets=[]), have)
