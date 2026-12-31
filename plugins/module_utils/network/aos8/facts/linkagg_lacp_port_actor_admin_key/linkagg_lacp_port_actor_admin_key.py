# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 linkagg_lacp_port_actor_admin_key fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.linkagg_lacp_port_actor_admin_key.linkagg_lacp_port_actor_admin_key import (
    LinkaggLacpPortActorAdminKeyArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.linkagg import (
    Aos8LinkaggFactsBase,
)


class LinkaggLacpPortActorAdminKeyFacts(Aos8LinkaggFactsBase):
    """The aos8 linkagg_lacp_port_actor_admin_key fact class"""

    RESOURCE = "linkagg_lacp_port_actor_admin_key"
    ARGSPEC = LinkaggLacpPortActorAdminKeyArgs
    KIND = "lacp port"
    ID = "port"
    ATTRIBUTES = (
        ("actor_admin_key", "actor admin-key", int),
        ("actor_system_id", "actor system-id", str),
        ("actor_system_priority", "actor system-priority", int),
        ("actor_port_priority", "actor port-priority", int),
        ("partner_admin_system_id", "partner admin-system-id", str),
        ("partner_admin_key", "partner admin-key", int),
        ("partner_admin_system_priority", "partner admin-system-priority", int),
        ("partner_admin_port", "partner admin-port", int),
        ("partner_admin_port_priority", "partner admin-port-priority", int),
    )
    # option, keyword and default states, which AOS does not show
    STATES = (
        ("actor_admin_state", "actor admin-state", ("active", "timeout", "aggregate")),
        ("partner_admin_state", "partner admin-state", ("aggregate",)),
    )
    ORDER = ("active", "timeout", "aggregate", "synchronize")

    def parse_line(self, item, text, remove):
        super(LinkaggLacpPortActorAdminKeyFacts, self).parse_line(item, text, remove)
        for option, keyword, default in self.STATES:
            if text.startswith(keyword + " "):
                shown = text.replace(keyword, "", 1).split()
                states = set(item.get(option, default))
                states = states.difference(shown) if remove else states.union(shown)
                item[option] = [state for state in self.ORDER if state in states]
