# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_ospf_area config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8VrfBase,
    dotted_area,
    vrf_prefix,
)


class IpOspfArea(Aos8VrfBase):
    """The aos8_ip_ospf_area config class"""

    RESOURCE = "ip_ospf_area"
    BACKBONE = "0.0.0.0"
    REPLACE_DEFAULTS = {"type": "normal", "summary": "enable"}

    def normalize(self, item):
        item = super(IpOspfArea, self).normalize(item)
        item["area_id"] = dotted_area(item["area_id"])
        return item

    def item_key(self, item):
        return (item.get("vrf_name"), item["area_id"])

    def comparable(self, item):
        return dict(self.REPLACE_DEFAULTS, **item)

    def order(self, item):
        # the backbone is created first and removed last
        return 0 if item["area_id"] == self.BACKBONE else 1

    def validate(self, item):
        if item.get("type", "normal") != "normal" and item["area_id"] == self.BACKBONE:
            self._module.fail_json(msg="the backbone area cannot be %s" % item["type"])
        if item.get("summary") == "disable" and item.get("type", "normal") == "normal":
            self._module.fail_json(
                msg="area %s: summary can only be disabled in a stub or nssa area"
                % item["area_id"],
            )

    def build_commands(self, state, want, have):
        if state == "merged":
            # AOS enables the summary again when the type goes back to normal
            for item in want:
                if item.get("type") == "normal":
                    item.setdefault("summary", "enable")
        return super(IpOspfArea, self).build_commands(state, want, have)

    def set_commands(self, want, have):
        area = "%sip ospf area %s" % (vrf_prefix(want), want["area_id"])
        commands = [] if have else [area]
        want, have = self.comparable(want), self.comparable(have or {})
        if want["type"] != have["type"]:
            commands.append("%s type %s" % (area, want["type"]))
            if want["type"] == "normal":
                return commands
        if want["summary"] != have["summary"]:
            commands.append("%s summary %s" % (area, want["summary"]))
        return commands

    def delete_commands(self, have):
        return ["%sno ip ospf area %s" % (vrf_prefix(have), have["area_id"])]
