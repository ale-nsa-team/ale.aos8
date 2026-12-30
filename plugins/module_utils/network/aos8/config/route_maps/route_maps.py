# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_route_maps config class
"""

import re

from collections import OrderedDict

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    quote,
    vrf_prefix,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.prefix_lists.prefix_lists import (
    network,
    route_control,
)


# words of AOS for the values that have another name in the module
TYPES = {
    "type-1": "external type1",
    "type-2": "external type2",
    "level-1": "level1",
    "level-2": "level2",
    "level-1-2": "level1-2",
}


class RouteMaps(Aos8ResourceBase):
    """The aos8_route_maps config class

    An item is one sequence. Its match and set lines are kept by key: a line that AOS
    accepts several times has its text as key, the other ones have their keyword.
    """

    RESOURCE = "route_maps"
    # what uses the route map still finds routes while it changes
    DELETE_FIRST = False

    def flatten(self, config):
        items = []
        for entry in config or []:
            name, vrf = entry["route_map"], entry.get("vrf")
            if len(name) > 20:
                self._module.fail_json(msg="%s has more than 20 characters" % name)
            base = {"vrf_name": None if vrf == "default" else vrf, "name": name}
            if not entry.get("entries"):
                items.append(dict(base, sequence=None))
            for sequence in entry.get("entries") or []:
                number = sequence["sequence"]
                if not 1 <= number <= 100:
                    self._module.fail_json(msg="%s: sequence goes from 1 to 100" % name)
                item = dict(base, sequence=number, lines=OrderedDict())
                if sequence.get("action"):
                    item["action"] = sequence["action"]
                self._where = "%s sequence %s" % (name, number)
                self._match(item["lines"], sequence.get("match") or {})
                self._set(item["lines"], sequence.get("set") or {})
                items.append(item)
        return items

    def _match(self, lines, match):
        def several(texts):
            for text in texts:
                lines[text] = text

        for family, longest in (("ip", 32), ("ipv6", 128)):
            values = match.get(family) or {}
            address, hop = values.get("address") or {}, values.get("next_hop") or {}
            several(
                "match %s-address %s" % (family, quote(x))
                for x in address.get("prefix_lists") or []
            )
            for entry in address.get("prefixes") or []:
                self._prefix(lines, family, entry, longest)
            for entry in hop.get("prefixes") or []:
                key = "match %s-nexthop %s" % (family, self._network(family, entry))
                lines[key] = "%s %s" % (key, entry.get("action") or "permit")
            several(
                "match %s-nexthop %s" % (family, quote(x)) for x in hop.get("prefix_lists") or []
            )
        several("match ipv4-interface %s" % quote(x) for x in match.get("interfaces") or [])
        several("match ipv6-interface %s" % quote(x) for x in match.get("ipv6_interfaces") or [])
        for metric in match.get("metrics") or []:
            key = "match metric %s" % metric["value"]
            lines[key] = "%s deviation %s" % (key, metric.get("deviation") or 0)
        several("match route-type %s" % TYPES.get(x, x) for x in match.get("route_types") or [])
        several("match protocol %s" % x for x in match.get("source_protocol") or [])
        several("match tag %s" % x for x in match.get("tags") or [])
        several("match name %s" % quote(x) for x in match.get("route_names") or [])

    def _network(self, family, entry):
        prefix = network(entry["prefix"])
        if not prefix or (":" in prefix) != (family == "ipv6"):
            values = (self._where, entry["prefix"], family)
            self._module.fail_json(msg="%s %s is not a prefix of the family %s" % values)
        return prefix

    def _prefix(self, lines, family, entry, longest):
        where = "%s %s" % (self._where, entry["prefix"])
        prefix = self._network(family, entry)
        afi = "ipv6" if family == "ipv6" else "ipv4"
        control = route_control(self._module, entry, afi, where) or "no-subnets"
        action = entry.get("action") or "permit"
        if (control, action) == ("aggregate", "deny"):
            self._module.fail_json(msg="%s: aggregate needs permit" % where)
        key = "match %s-address %s" % (family, prefix)
        lines[key] = "%s redist-control %s %s" % (key, control, action)

    def _set(self, lines, values):
        metric = values.get("metric") or {}
        if metric.get("value") == 0:
            self._module.fail_json(msg="%s: the metric cannot be 0" % self._where)
        # a part of the metric that is not given comes from the switch
        parts = tuple(metric.get(key) for key in ("value", "effect"))
        if parts != (None, None):
            lines["set metric"] = parts
        kind, level = values.get("metric_type"), values.get("level")
        numbers = (values.get("community") or {}).get("number")
        for keyword, value in (
            ("metric-type", TYPES.get(kind, kind)),
            ("tag", values.get("tag")),
            ("community", quote(" ".join(numbers)) if numbers else None),
            ("local-preference", values.get("local_preference")),
            ("level", TYPES.get(level, level)),
            ("ip-nexthop", self._hop(values, "ip")),
            ("ipv6-nexthop", self._hop(values, "ipv6")),
        ):
            if value is not None:
                lines["set " + keyword] = "set %s %s" % (keyword, value)

    @staticmethod
    def _hop(values, family):
        return ((values.get(family) or {}).get("next_hop") or {}).get("address")

    def item_key(self, item):
        return (item["vrf_name"], item["name"], item["sequence"])

    def item_scope(self, item):
        return self.item_key(item)[:2]

    def matches_delete(self, want, have):
        end = 2 if want["sequence"] is None else 3
        return self.item_key(want)[:end] == self.item_key(have)[:end]

    def order(self, item):
        return item["sequence"] or 0

    def _complete(self, item, current, state):
        """The sequence as it must be on the switch."""
        old = (current or {}).get("lines") or {}
        lines = OrderedDict(old) if state == "merged" else OrderedDict()
        lines.update(item["lines"])
        metric = lines.get("set metric")
        if isinstance(metric, tuple):
            found = re.match(r"set metric (\S+) effect (\S+)", old.get("set metric") or "")
            known = found.groups() if found and state == "merged" else (None, "replace")
            value, effect = (part or known[index] for index, part in enumerate(metric))
            if value is None:
                self._module.fail_json(
                    msg="%s sequence %s: the metric needs a value"
                    % (item["name"], item["sequence"]),
                )
            lines["set metric"] = "set metric %s effect %s" % (value, effect)
        action = item.get("action")
        if not action:
            action = current["action"] if current and state == "merged" else "permit"
        return dict(item, action=action, lines=lines)

    def build_commands(self, state, want, have):
        have = [self._complete(item, None, "replaced") for item in have]
        if state != "deleted":
            found = dict((self.item_key(item), item) for item in have)
            want = [
                (
                    self._complete(item, found.get(self.item_key(item)), state)
                    if item["sequence"] is not None
                    else item
                )
                for item in want
            ]
        self._found = have
        return super(RouteMaps, self).build_commands(state, want, have)

    def comparable(self, item):
        if item["sequence"] is None:
            return None
        return (item["action"], sorted(item["lines"].values()))

    @staticmethod
    def _line(item, remove=""):
        line = "%s%sip route-map %s" % (vrf_prefix(item), remove, quote(item["name"]))
        return (
            line if item["sequence"] is None else "%s sequence-number %s" % (line, item["sequence"])
        )

    def set_commands(self, want, have):
        if want["sequence"] is None:
            # a route map without a sequence: nothing to create
            return []
        old = have["lines"] if have else {}
        line, no_line = self._line(want), self._line(want, "no ")
        commands = []
        if not have or have["action"] != want["action"]:
            commands.append("%s action %s" % (line, want["action"]))
        for key, text in want["lines"].items():
            if old.get(key) == text:
                continue
            commands.append("%s %s" % (line, text))
        commands += [
            "%s %s" % (no_line, text) for key, text in old.items() if key not in want["lines"]
        ]
        return commands

    def delete_commands(self, have):
        return [self._line(have, "no ")]

    def finalize(self, commands, want, have):
        """One command removes a route map when all its sequences go."""
        maps = OrderedDict()
        for item in self._found:
            maps.setdefault(self.item_scope(item), []).append(item)
        for items in maps.values():
            lines = [self._line(item, "no ") for item in items]
            line = self._line(dict(items[0], sequence=None))
            if all(text in commands for text in lines) and not any(
                command.startswith(line + " ") for command in commands
            ):
                whole = self._line(dict(items[0], sequence=None), "no ")
                place = min(commands.index(text) for text in lines)
                commands[place] = whole
                commands = [command for command in commands if command not in lines]
        return commands
