# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_service_access config class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    quote,
)


class ServiceAccess(Aos8ResourceBase):
    """The aos8_service_access config class"""

    RESOURCE = "service_access"

    def flatten(self, config):
        items = []
        for entry in super(ServiceAccess, self).flatten(config):
            port, first = entry.pop("port", None), entry.pop("agg_id", None)
            last = entry.pop("agg_id_range_end", None) or first
            if (port is None) == (first is None):
                self._module.fail_json(msg="each entry needs either port or agg_id")
            segment = entry.pop("es_description", None)
            if segment and entry.setdefault("description", segment) != segment:
                self._module.fail_json(msg="description and es_description must be the same")
            if port:
                match = re.match(r"(.*/)(\d+)-(\d+)$", port)
                numbers = range(int(match.group(2)), int(match.group(3)) + 1) if match else []
                names = ["port %s%d" % (match.group(1), number) for number in numbers] or [
                    "port " + port
                ]
            else:
                names = ["linkagg %d" % number for number in range(first, last + 1)]
            items.extend(dict(entry, name=name) for name in names)
        return items

    def item_key(self, item):
        return item["name"]

    def comparable(self, item):
        segment = item.get("evpn_ethernet_segment") == "enable"
        return dict(
            hybrid=item.get("hybrid", "disable"),
            vlan_xlation=item.get("vlan_xlation", "disable"),
            description=item.get("description"),
            segment=segment,
            esi=item.get("esi") if segment else None,
            multi_homing=item.get("multi_homing", "single-active") if segment else None,
        )

    def build_commands(self, state, want, have):
        if state in ("replaced", "overridden"):
            found = dict((item["name"], item) for item in have)
            for item in want:
                if "vlan_xlation" in found.get(item["name"], {}):
                    item.setdefault("vlan_xlation", found[item["name"]]["vlan_xlation"])
        return super(ServiceAccess, self).build_commands(state, want, have)

    def set_commands(self, want, have):
        new, old = self.comparable(want), self.comparable(have or {})
        start = "service access %s" % want["name"]
        commands, text = [], ""
        if new["segment"] and old["segment"] and new["multi_homing"] != old["multi_homing"]:
            values = (want["name"], old["multi_homing"], new["multi_homing"])
            self._module.fail_json(
                msg="%s is %s, AOS cannot change it to %s. Remove the access port first" % values,
            )
        if old["segment"] and not new["segment"]:
            commands.append(start + " evpn-ethernet-segment disable")
        if new["hybrid"] != old["hybrid"]:
            text += " hybrid %s" % new["hybrid"]
        if new["description"] != old["description"]:
            if new["description"]:
                text += " description %s" % quote(new["description"])
            else:
                commands.append(start + " no description")
        if new["vlan_xlation"] != old["vlan_xlation"]:
            text += " vlan-xlation %s" % new["vlan_xlation"]
        if new["segment"] and (not old["segment"] or new["esi"] != old["esi"]):
            text += self._segment(new)
        if text or not have:
            commands.append(start + text)
        return commands

    @staticmethod
    def _segment(new):
        text = " evpn-ethernet-segment enable"
        if new["esi"]:
            text += " esi %s" % new["esi"]
        # single-active is the default value, so it is not sent
        if new["multi_homing"] == "all-active":
            text += " multi-homing all-active"
        return text

    def delete_commands(self, have):
        return ["no service access %s" % have["name"]]
