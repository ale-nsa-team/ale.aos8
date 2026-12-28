# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_vlan_members_tagged config class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
)


class VlanMembersTagged(Aos8ResourceBase):
    """The aos8_vlan_members_tagged config class

    The engine works on single memberships: one VLAN and one port or link aggregate.
    The commands group them in ranges again.
    """

    RESOURCE = "vlan_members_tagged"
    PORT = re.compile(r"^((?:\d+/){1,2})(\d+)([A-Za-z]?)$")

    def _fail(self, message):
        self._module.fail_json(msg=message)

    def flatten(self, config):
        items = []
        for entry in super(VlanMembersTagged, self).flatten(config):
            first = entry["vlan_id"]
            last = entry.get("vlan_id_range_end", first)
            if last < first:
                self._fail("VLAN range %s-%s is not valid" % (first, last))
            members = self._members(entry)
            for vlan in range(first, last + 1):
                items.extend({"vlan_id": vlan, "member": member} for member in members)
        return items

    def _members(self, entry):
        if entry["member_type"] == "linkagg":
            first = entry.get("agg_id")
            if first is None:
                self._fail("agg_id is required when member_type is linkagg")
            last = entry.get("agg_id_range_end", first)
            if last < first:
                self._fail("link aggregate range %s-%s is not valid" % (first, last))
            return [("linkagg", "", number, "") for number in range(first, last + 1)]
        if not entry.get("port"):
            self._fail("port is required when member_type is port")
        match = self.PORT.match(entry["port"])
        if not match:
            self._fail("%s is not a valid port" % entry["port"])
        slot, first, letter = match.group(1), int(match.group(2)), match.group(3)
        last = str(entry.get("port_range_end") or first)
        if last.startswith(slot):
            last = last.replace(slot, "", 1)
        if not last.isdigit() or int(last) < first or (letter and int(last) != first):
            self._fail(
                "port range %s to %s is not valid" % (entry["port"], entry.get("port_range_end"))
            )
        return [("port", slot, number, letter) for number in range(first, int(last) + 1)]

    def item_key(self, item):
        return (item["vlan_id"], item["member"])

    def item_scope(self, item):
        return item["vlan_id"]

    def set_commands(self, want, have):
        return [self.item_key(want)]

    def delete_commands(self, have):
        return [self.item_key(have)]

    def build_commands(self, state, want, have):
        have_keys = set(self.item_key(item) for item in have)
        want_keys = set(self.item_key(item) for item in want)
        if state == "deleted":
            add, remove = set(), have_keys & want_keys if want else have_keys
        else:
            add, remove = want_keys - have_keys, set()
            if state == "replaced":
                vlans = set(key[0] for key in want_keys)
                remove = set(key for key in have_keys - want_keys if key[0] in vlans)
            elif state == "overridden":
                remove = have_keys - want_keys
        return ["no vlan %s members %s" % group for group in self._groups(remove)] + [
            "vlan %s members %s tagged" % group for group in self._groups(add)
        ]

    @staticmethod
    def _ranges(numbers):
        """[1, 2, 3, 7] -> ["1-3", "7"]"""
        result = []
        for number in sorted(numbers):
            if result and number == result[-1][1] + 1:
                result[-1][1] = number
            else:
                result.append([number, number])
        return ["%s" % a if a == b else "%s-%s" % (a, b) for a, b in result]

    def _groups(self, keys):
        """Groups single memberships in (VLAN range, member range) pairs."""
        members = {}
        for vlan, (kind, slot, number, letter) in keys:
            members.setdefault(vlan, {}).setdefault((kind, slot, letter), []).append(number)
        vlans = {}
        for vlan, families in members.items():
            for (kind, slot, letter), numbers in families.items():
                single = kind == "linkagg" or letter
                for text in [str(n) for n in sorted(numbers)] if single else self._ranges(numbers):
                    order = (kind == "linkagg", slot, int(text.split("-")[0]), letter)
                    vlans.setdefault((order, "%s %s%s%s" % (kind, slot, text, letter)), []).append(
                        vlan
                    )
        pairs = []
        for (order, text), numbers in vlans.items():
            for vlan in self._ranges(numbers):
                pairs.append((int(vlan.split("-")[0]), order, vlan, text))
        return [(vlan, text) for _first, _order, vlan, text in sorted(pairs)]
