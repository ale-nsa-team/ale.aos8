# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_linkagg_lacp_port_actor_admin_key config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.linkagg import (
    Aos8LinkaggBase,
)


class LinkaggLacpPortActorAdminKey(Aos8LinkaggBase):
    """The aos8_linkagg_lacp_port_actor_admin_key config class"""

    RESOURCE = "linkagg_lacp_port_actor_admin_key"
    KIND = "lacp port"
    ID = "port"
    ATTRIBUTES = (
        ("actor_admin_key", "actor admin-key"),
        ("actor_system_id", "actor system-id"),
        ("actor_system_priority", "actor system-priority"),
        ("actor_port_priority", "actor port-priority"),
        ("partner_admin_system_id", "partner admin-system-id"),
        ("partner_admin_key", "partner admin-key"),
        ("partner_admin_system_priority", "partner admin-system-priority"),
        ("partner_admin_port", "partner admin-port"),
        ("partner_admin_port_priority", "partner admin-port-priority"),
    )
    # option, keyword, states that can be set and default ones
    STATES = (
        (
            "actor_admin_state",
            "actor admin-state",
            ("active", "timeout", "aggregate"),
            ("active", "timeout", "aggregate"),
        ),
        (
            "partner_admin_state",
            "partner admin-state",
            ("active", "timeout", "aggregate", "synchronize"),
            ("aggregate",),
        ),
    )
    # AOS changes them only when the port is added
    FIXED = ("actor_admin_key", "partner_admin_key")

    @staticmethod
    def _states(item, option, usable, default):
        given = item.get(option)
        if given is None or "none" in given:
            return list(default)
        # AOS always keeps the state aggregate of the partner
        kept = default if option == "partner_admin_state" else ()
        return [state for state in usable if state in given or state in kept]

    def comparable(self, item):
        item = super(LinkaggLacpPortActorAdminKey, self).comparable(item)
        for option, _keyword, usable, default in self.STATES:
            item[option] = self._states(item, option, usable, default)
        return item

    def validate(self, item):
        if item.get("actor_admin_key") is None:
            self._module.fail_json(msg="port %s needs actor_admin_key" % item["port"])

    def set_commands(self, want, have):
        commands = []
        if have and any(want.get(option) != have.get(option) for option in self.FIXED):
            commands, have = self.delete_commands(have), None
        have = have or {}
        commands += self.attribute_commands(want, have)
        for option, keyword, usable, default in self.STATES:
            new = self._states(want, option, usable, default)
            old = self._states(have, option, usable, default)
            if new == old:
                continue
            # AOS starts again from the default states at each command, so one command gives them all
            left_out = [state for state in default if state not in new]
            commands.append(
                "%s %s %s" % (self.line(want, bool(left_out)), keyword, " ".join(left_out or new))
            )
        return commands
