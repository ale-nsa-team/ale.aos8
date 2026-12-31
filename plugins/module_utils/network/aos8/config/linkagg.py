# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
Common parts of the link aggregation resource modules
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    quote,
)


PORT = re.compile(r"^((?:\d+/){1,2})(\d+)([A-Za-z]?)$")


def expand_ports(port, range_end=None):
    """The ports of a range: 1/1/5 and 7 -> 1/1/5, 1/1/6, 1/1/7"""
    match = PORT.match(str(port))
    if not match:
        raise ValueError("%s is not a valid port" % port)
    slot, first, letter = match.group(1), int(match.group(2)), match.group(3)
    last = str(range_end) if range_end is not None else str(first)
    if last.startswith(slot):
        last = last.replace(slot, "", 1)
    if letter and last.endswith(letter):
        last = last[:-1]
    if not last.isdigit() or int(last) < first:
        raise ValueError("port range %s to %s is not valid" % (port, range_end))
    return ["%s%s%s" % (slot, number, letter) for number in range(first, int(last) + 1)]


def mac_address(value):
    """The form of a MAC address shown by AOS: 0-20-DA-1-2-3 -> 00:20:da:01:02:03"""
    return ":".join(part.zfill(2) for part in re.split(r"[:-]", str(value).lower()))


class Aos8LinkaggBase(Aos8ResourceBase):
    """Link aggregates, or ports of link aggregates. AOS shows ranges one by one."""

    KIND = None
    ID = "agg_id"
    # option and keyword of each attribute that has its own configuration line
    ATTRIBUTES = ()
    MAC_ADDRESSES = ("actor_system_id", "partner_system_id", "partner_admin_system_id")

    def flatten(self, config):
        items = []
        for entry in super(Aos8LinkaggBase, self).flatten(config):
            last = entry.pop("%s_range_end" % self.ID, None)
            for option in self.MAC_ADDRESSES:
                if entry.get(option):
                    entry[option] = mac_address(entry[option])
            try:
                items.extend(dict(entry, **{self.ID: item}) for item in self._expand(entry, last))
            except ValueError as exc:
                self._module.fail_json(msg=str(exc))
        return items

    def _expand(self, entry, last):
        first = entry[self.ID]
        if self.ID == "port":
            return expand_ports(first, last)
        last = first if last is None else last
        if last < first:
            raise ValueError("link aggregate range %s to %s is not valid" % (first, last))
        return range(first, last + 1)

    def item_key(self, item):
        return item[self.ID]

    def line(self, item, remove=False):
        return "%slinkagg %s %s" % ("no " if remove else "", self.KIND, item[self.ID])

    @staticmethod
    def value(option, value):
        return quote(value) if option == "name" else value

    def attribute_commands(self, want, have):
        """The commands for the attributes that are different on an existing item."""
        commands = []
        for option, keyword in self.ATTRIBUTES:
            new, old = want.get(option), have.get(option)
            if new is None and old is not None:
                commands.append("%s %s" % (self.line(want, remove=True), keyword))
            elif new != old:
                commands.append("%s %s %s" % (self.line(want), keyword, self.value(option, new)))
        return commands

    def delete_commands(self, have):
        return [self.line(have, remove=True)]


class Aos8LinkaggAttributeBase(Aos8LinkaggBase):
    """One attribute of link aggregates, or of ports, created by another module."""

    def validate(self, item):
        option = self.ATTRIBUTES[0][0]
        if item.get(option) is None:
            self._module.fail_json(msg="%s %s needs %s" % (self.ID, item[self.ID], option))

    def set_commands(self, want, have):
        return self.attribute_commands(want, have or {})

    def delete_commands(self, have):
        return self.attribute_commands({self.ID: have[self.ID]}, have)


class Aos8LinkaggGroupBase(Aos8LinkaggBase):
    """Link aggregates, static or dynamic."""

    REPLACE_DEFAULTS = {"admin_state": "enable"}
    # AOS does not show this one
    DEFAULT_HASH = "source-and-destination-ip"

    def normalize(self, item):
        if item.pop("multi_chassis_active", False):
            self._module.fail_json(msg="AOS 8 does not support multi_chassis_active")
        return item

    def comparable(self, item):
        item = super(Aos8LinkaggGroupBase, self).comparable(item)
        item.setdefault("hash", self.DEFAULT_HASH)
        return item

    def validate(self, item):
        if item.get("size") is None:
            self._module.fail_json(msg="link aggregate %s needs size" % item["agg_id"])

    def set_commands(self, want, have):
        if have and want["size"] != have["size"]:
            self._module.warn(
                "Link aggregate %s is removed and created again to change its size. "
                "Check the VLANs, router ports and services that use it." % want["agg_id"],
            )
            return self.delete_commands(have) + self._create(want)
        if not have:
            return self._create(want)
        commands = self.attribute_commands(want, have)
        want, have = self.comparable(want), self.comparable(have)
        for option, keyword in (("hash", "hash"), ("admin_state", "admin-state")):
            if want.get(option) is not None and want[option] != have.get(option):
                commands.append("%s %s %s" % (self.line(want), keyword, want[option]))
        return commands

    def _create(self, item):
        parts = [self.line(item), "size %s" % item["size"]]
        options = self.ATTRIBUTES[:1] + (("admin_state", "admin-state"),) + self.ATTRIBUTES[1:]
        for option, keyword in options + (("hash", "hash"),):
            if item.get(option) is not None:
                parts.append("%s %s" % (keyword, self.value(option, item[option])))
        return [" ".join(parts)]
