# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_lacp_interfaces config class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.linkagg_lacp_port_actor_admin_key.linkagg_lacp_port_actor_admin_key import (
    LinkaggLacpPortActorAdminKey,
)


class LacpInterfaces(LinkaggLacpPortActorAdminKey):
    """The aos8_lacp_interfaces config class

    The options are the ones of the class above, with the names of the other vendors.
    """

    RESOURCE = "lacp_interfaces"
    NAMES = (
        ("port_priority", None, "actor_port_priority"),
        ("system", "priority", "actor_system_priority"),
        ("system", "address", "actor_system_id"),
        ("partner", "system_address", "partner_admin_system_id"),
        ("partner", "system_priority", "partner_admin_system_priority"),
        ("partner", "key", "partner_admin_key"),
        ("partner", "port", "partner_admin_port"),
        ("partner", "port_priority", "partner_admin_port_priority"),
    )
    # the port states behind each option
    FLAGS = (("mode", "active", "passive", "active"), ("rate", "fast", "normal", "timeout"))
    keys = {}

    def flatten(self, config):
        entries = []
        for entry in config or []:
            item = {"port": entry["name"]}
            for option, suboption, name in self.NAMES:
                value = entry.get(option)
                if suboption:
                    value = (value or {}).get(suboption)
                if value is not None:
                    item[name] = value
            for option, _on, _off, state in self.FLAGS:
                if entry.get(option):
                    item[state] = entry[option]
            entries.append(item)
        return super(LacpInterfaces, self).flatten(entries)

    def build_commands(self, state, want, have):
        if self.state != "rendered":
            snapshot = self._connection.get("show configuration snapshot linkagg") or ""
            self.keys = dict(
                re.findall(r"(?m)^linkagg lacp port (\S+) actor admin-key (\d+)", snapshot)
            )
        for item in want:
            if item["port"] not in self.keys and self.state not in ("rendered", "deleted"):
                if not self._module.check_mode:
                    self._module.fail_json(msg="port %s is not in LACP" % item["port"])
        return super(LacpInterfaces, self).build_commands(state, want, have)

    def comparable(self, item):
        return super(LacpInterfaces, self).comparable(self._complete(item))

    def _complete(self, item):
        """Adds the key of the port, and turns the options into port states."""
        item = dict(item)
        states = ["aggregate"]
        for _option, on, _off, state in self.FLAGS:
            if item.pop(state, on) == on:
                states.append(state)
        if item["port"] in self.keys:
            item["actor_admin_key"] = int(self.keys[item["port"]])
        return dict(item, actor_admin_state=states)

    def validate(self, item):
        pass

    def set_commands(self, want, have):
        have = self._complete(have) if have else None
        return super(LacpInterfaces, self).set_commands(self._complete(want), have)

    def delete_commands(self, have):
        if "actor_admin_state" in have:
            # the port is taken out of LACP to be put back with other options
            return super(LacpInterfaces, self).delete_commands(have)
        back = {"port": have["port"]}
        return (
            self.set_commands(back, have) if self.comparable(back) != self.comparable(have) else []
        )
