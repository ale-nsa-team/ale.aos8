# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_spb_interfaces config class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
)


class SpbInterfaces(Aos8ResourceBase):
    """The aos8_spb_interfaces config class"""

    RESOURCE = "spb_interfaces"
    # the new links first, so that the switch stays in the fabric
    DELETE_FIRST = False
    # option, keyword of AOS, default value, lowest and highest value, in the order of AOS
    SETTINGS = (
        ("metric", "metric", 10, 1, 16777214),
        ("hello_interval", "hello-interval", 9, 1, 20000),
        ("hello_multiplier", "hello-multiplier", 3, 2, 100),
        ("priority", "priority", 64, 0, 127),
        ("type", "type", "p2p", None, None),
        ("admin_state", "admin-state", "enable", None, None),
    )
    # longest configuration of an interface that has a type
    LONGEST = 99

    def flatten(self, config):
        items = []
        for entry in config or []:
            entry = dict((name, value) for name, value in entry.items() if value is not None)
            port, aggregate = entry.pop("port", None), entry.pop("agg_id", None)
            if (port is None) == (aggregate is None):
                self._module.fail_json(msg="each entry needs either port or agg_id")
            names = ["linkagg %s" % aggregate]
            if port:
                names = ["port " + port]
                match = re.match(r"(.*/)(\d+)-(\d+)$", port)
                if match:
                    numbers = range(int(match.group(2)), int(match.group(3)) + 1)
                    names = ["port %s%s" % (match.group(1), number) for number in numbers]
            items.extend(dict(entry, name=name) for name in names)
        return items

    def item_key(self, item):
        return item["name"]

    def comparable(self, item):
        return dict((entry[0], item.get(entry[0], entry[2])) for entry in self.SETTINGS)

    def validate(self, item):
        for name, _keyword, _default, low, high in self.SETTINGS:
            if low is not None and name in item and not low <= item[name] <= high:
                values = (item["name"], name, low, high)
                self._module.fail_json(msg="%s: %s goes from %s to %s" % values)

    def _text(self, new, old):
        return "".join(
            " %s %s" % (keyword, new[name])
            for name, keyword, _default, _low, _high in self.SETTINGS
            if new[name] != old[name]
        )

    def set_commands(self, want, have):
        new, default = self.comparable(want), self.comparable({})
        line = "spb isis interface %s" % want["name"]
        length = len(line + self._text(new, default))
        # AOS keeps the type p2p in its configuration after another type
        typed = new["type"] != "p2p"
        if not typed and (have or {}).get("type"):
            typed, length = True, length + len(" type p2p")
        if typed and length > self.LONGEST:
            values = (want["name"], length - self.LONGEST)
            self._module.fail_json(
                msg="%s has too many settings for an interface with a type. "
                "Leave a setting at its default value, or remove %s characters" % values,
            )
        return [line + self._text(new, self.comparable(have) if have else default)]

    def delete_commands(self, have):
        return ["no spb isis interface %s" % have["name"]]

    def execute_module(self):
        result = super(SpbInterfaces, self).execute_module()
        if "after" in result and self.state != "deleted":
            # AOS accepts a port that the switch does not have, without creating anything
            found = set(item["name"] for item in self._items(result["after"]))
            wanted = self._items(self._module.params["config"])
            missing = [item["name"] for item in wanted if item["name"] not in found]
            if missing:
                result["changed"] = result["before"] != result["after"]
                self._module.fail_json(
                    msg="The switch does not have %s" % ", ".join(missing), **result
                )
        return result
