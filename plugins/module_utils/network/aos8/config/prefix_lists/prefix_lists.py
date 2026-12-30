# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_prefix_lists config class
"""

import ipaddress

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    quote,
    vrf_prefix,
)


KEYWORDS = {"ipv4": "ip", "ipv6": "ipv6"}
LONGEST = {"ipv4": 32, "ipv6": 128}


def network(prefix):
    """The prefix as AOS writes it, None when it is not valid."""
    try:
        return str(ipaddress.ip_network(str(prefix), strict=False)) if "/" in str(prefix) else None
    except ValueError:
        return None


def route_control(module, entry, afi, where):
    """The keyword of AOS for the routes that an entry selects, None when it is not given."""
    if entry.get("le") is not None:
        if entry["le"] != LONGEST[afi]:
            module.fail_json(msg="%s: le can only be %s for %s" % (where, LONGEST[afi], afi))
        if entry.get("aggregate"):
            module.fail_json(msg="%s cannot have le and aggregate" % where)
        return "all-subnets"
    if entry.get("aggregate") is None:
        return None
    return "aggregate" if entry["aggregate"] else "no-subnets"


class PrefixLists(Aos8ResourceBase):
    """The aos8_prefix_lists config class

    The configuration is a list of items: one for each prefix list and one for each prefix.
    """

    RESOURCE = "prefix_lists"
    # a route map can use the list: its new prefixes come first
    DELETE_FIRST = False

    def flatten(self, config):
        items = []
        for family in config or []:
            vrf = None if family.get("vrf") == "default" else family.get("vrf")
            base = {"vrf_name": vrf, "afi": family["afi"]}
            if not family.get("prefix_lists"):
                items.append(dict(base, name=None))
            for entry in family.get("prefix_lists") or []:
                if len(entry["name"]) > 20:
                    self._module.fail_json(msg="%s has more than 20 characters" % entry["name"])
                items.append(dict(base, name=entry["name"], prefix=None))
                for prefix in entry.get("entries") or []:
                    items.append(self._entry(dict(base, name=entry["name"]), prefix))
        return items

    def _entry(self, base, entry):
        where = "%s %s" % (base["name"], entry["prefix"])
        prefix = network(entry["prefix"])
        if not prefix or (":" in prefix) != (base["afi"] == "ipv6"):
            self._module.fail_json(msg="%s is not a prefix of the family %s" % (where, base["afi"]))
        control = route_control(self._module, entry, base["afi"], where)
        values = {"action": entry.get("action"), "control": control}
        return dict(base, prefix=prefix, **dict((k, v) for k, v in values.items() if v is not None))

    def item_key(self, item):
        return (item["vrf_name"], item["afi"], item["name"], item.get("prefix"))

    def item_scope(self, item):
        return self.item_key(item)[:3]

    def matches_delete(self, want, have):
        end = 3 if want["name"] else 2
        return self.item_key(want)[:end] == self.item_key(have)[:end]

    @staticmethod
    def _values(item):
        return (item.get("action", "permit"), item.get("control", "no-subnets"))

    def comparable(self, item):
        return self._values(item) if item.get("prefix") else None

    def validate(self, item):
        if item.get("prefix") and self._values(item) == ("deny", "aggregate"):
            self._module.fail_json(
                msg="%s %s: aggregate needs permit" % (item["name"], item["prefix"])
            )

    def order(self, item):
        return 1 if item.get("prefix") else 0

    @staticmethod
    def _line(item, remove=""):
        keyword = KEYWORDS[item["afi"]]
        return "%s%s%s access-list %s" % (vrf_prefix(item), remove, keyword, quote(item["name"]))

    def set_commands(self, want, have):
        if not want["name"]:
            return []
        if not want.get("prefix"):
            return [self._line(want)]
        values = (self._line(want), want["prefix"]) + self._values(want)
        return ["%s address %s action %s redist-control %s" % values]

    def delete_commands(self, have):
        line = self._line(have, "no ")
        return ["%s address %s" % (line, have["prefix"])] if have.get("prefix") else [line]

    def finalize(self, commands, want, have):
        """The removal of a list also removes its prefixes."""
        gone = tuple(
            line + " " for line in (self._line(item, "no ") for item in have) if line in commands
        )
        return [command for command in commands if not command.startswith(gone or ("\n",))]
