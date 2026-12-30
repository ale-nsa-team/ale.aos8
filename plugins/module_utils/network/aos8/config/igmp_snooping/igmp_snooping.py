# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_igmp_snooping config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
)


class IgmpSnooping(Aos8ResourceBase):
    """The aos8_igmp_snooping config class

    The configuration is a list of items: the switch, with the VLAN 0, and the VLANs.
    """

    RESOURCE = "igmp_snooping"
    # option, keyword of AOS, factor, lowest and highest value
    SETTINGS = (
        ("snooping", "admin-state", None, None, None),
        ("version", "version", 1, 1, 3),
        ("querier", "querying", None, None, None),
        ("fast_leave", "zapping", None, None, None),
        ("proxy", "proxying", None, None, None),
        ("query_interval", "query-interval", 1, 1, 65535),
        ("query_max_response_time", "query-response-interval", 10, 1, 6553),
        ("last_member_query_interval", "last-member-query-interval", 10, 1, 6553),
        ("robustness_variable", "robustness", 1, 1, 7),
    )

    def flatten(self, config):
        config = config or {}
        items = []
        if config.get("snooping") is not None:
            items.append({"vlan_id": 0, "snooping": config["snooping"]})
        for vlan in config.get("vlans") or []:
            items.append(dict((k, v) for k, v in vlan.items() if v is not None))
        return items

    def item_key(self, item):
        return item["vlan_id"]

    def order(self, item):
        return item["vlan_id"]

    def validate(self, item):
        for name, _keyword, _factor, low, high in self.SETTINGS:
            if low and item.get(name) is not None and not low <= item[name] <= high:
                values = (item["vlan_id"], name, low, high)
                self._module.fail_json(msg="VLAN %s: %s goes from %s to %s" % values)

    @staticmethod
    def _line(item, remove=""):
        vlan = " vlan %s" % item["vlan_id"] if item["vlan_id"] else ""
        return "%sip multicast%s" % (remove, vlan)

    def set_commands(self, want, have):
        have = have or {}
        commands = []
        for name, keyword, factor, _low, _high in self.SETTINGS:
            new, old = want.get(name), have.get(name)
            if new == old:
                continue
            if new is None:
                commands.append("%s %s" % (self._line(want, "no "), keyword))
                continue
            value = new * factor if factor else ("enable" if new else "disable")
            commands.append("%s %s %s" % (self._line(want), keyword, value))
        return commands

    def delete_commands(self, have):
        return self.set_commands({"vlan_id": have["vlan_id"]}, have)
