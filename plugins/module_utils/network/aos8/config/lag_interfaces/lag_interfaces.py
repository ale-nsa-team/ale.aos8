# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_lag_interfaces config class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.linkagg_lacp_agg_size.linkagg_lacp_agg_size import (
    LinkaggLacpAggSize,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.linkagg_static_agg_size.linkagg_static_agg_size import (
    LinkaggStaticAggSize,
)


class LagInterfaces(Aos8ResourceBase):
    """The aos8_lag_interfaces config class

    The classes of the modules for static and dynamic link aggregates write the commands
    of the link aggregates. This one adds their ports.
    """

    RESOURCE = "lag_interfaces"
    REPLACE_DEFAULTS = LinkaggStaticAggSize.REPLACE_DEFAULTS

    def __init__(self, module):
        super(LagInterfaces, self).__init__(module)
        self.kinds = {"static": LinkaggStaticAggSize(module), "lacp": LinkaggLacpAggSize(module)}
        self.owners = {}

    def flatten(self, config):
        items = []
        for entry in super(LagInterfaces, self).flatten(config):
            ports = [port["member"] for port in entry.pop("members", [])]
            # writes the MAC addresses as AOS does
            entry = self.kinds["lacp"].flatten([entry])[0]
            items.append(dict(entry, members=ports))
        return items

    def item_key(self, item):
        return item["agg_id"]

    def comparable(self, item):
        values = dict(
            (key, value) for key, value in item.items() if key != "members" and value is not None
        )
        return (self.kinds[item["type"]].comparable(values), sorted(item["members"]))

    def validate(self, item):
        number, kind = item["agg_id"], item.get("type")
        if not kind:
            self._module.fail_json(msg="link aggregate %s needs type" % number)
        self.kinds[kind].validate(item)
        if kind == "static":
            wrong = [
                key
                for key in item
                if key.startswith(("actor_", "partner_")) and item[key] is not None
            ]
            if wrong:
                self._module.fail_json(
                    msg="static link aggregate %s cannot have %s" % (number, wrong[0])
                )
        elif item["members"] and item.get("actor_admin_key") is None:
            self._module.fail_json(
                msg="link aggregate %s needs actor_admin_key for its members" % number
            )

    def build_commands(self, state, want, have):
        found = dict((item["agg_id"], item) for item in have)
        self.owners = dict((port, item) for item in have for port in item["members"])
        for item in want if state != "deleted" else []:
            current = found.get(item["agg_id"])
            if current:
                item.setdefault("type", current["type"])
                if state == "merged":
                    new = [port for port in item["members"] if port not in current["members"]]
                    item["members"] = current["members"] + new
        return super(LagInterfaces, self).build_commands(state, want, have)

    @staticmethod
    def _leave(port, item):
        return "no linkagg %s port %s" % (item["type"], port)

    @staticmethod
    def _join(port, item):
        if item["type"] == "static":
            return "linkagg static port %s agg %s" % (port, item["agg_id"])
        return "linkagg lacp port %s actor admin-key %s" % (port, item["actor_admin_key"])

    def set_commands(self, want, have):
        kind = self.kinds[want["type"]]
        fixed = ("type", "size", "actor_admin_key")
        again = have and any(want.get(key) != have.get(key) for key in fixed)
        old = have["members"] if have and not again else []
        commands = [
            self._leave(port, have) for port in (have["members"] if have else []) if port not in old
        ]
        commands += [self._leave(port, have) for port in old if port not in want["members"]]
        joined = [port for port in want["members"] if port not in old]
        for port in joined:
            owner = self.owners.get(port)
            if owner and owner["agg_id"] != want["agg_id"]:
                commands.append(self._leave(port, owner))
        if have and have["type"] != want["type"]:
            commands += self.kinds[have["type"]].delete_commands(have) + kind.set_commands(
                want, None
            )
        elif not have or kind.comparable(self._values(want)) != kind.comparable(self._values(have)):
            commands += kind.set_commands(self._values(want), self._values(have) if have else None)
        return commands + [self._join(port, want) for port in joined]

    @staticmethod
    def _values(item):
        return dict((key, value) for key, value in item.items() if key not in ("type", "members"))

    def delete_commands(self, have):
        commands = [self._leave(port, have) for port in have["members"]]
        return commands + self.kinds[have["type"]].delete_commands(have)

    def finalize(self, commands, want, have):
        """Every port leaves its link aggregate before another one can take it."""

        def step(command):
            found = re.match(r"(no )?linkagg \w+ port ", command)
            return (0 if found.group(1) else 2) if found else 1

        return sorted(dict.fromkeys(commands), key=step)
