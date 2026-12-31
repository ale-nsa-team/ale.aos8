# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 lacp_interfaces fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.lacp_interfaces.lacp_interfaces import (
    LacpInterfacesArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.linkagg_lacp_port_actor_admin_key.linkagg_lacp_port_actor_admin_key import (
    LinkaggLacpPortActorAdminKeyFacts,
)


class LacpInterfacesFacts(LinkaggLacpPortActorAdminKeyFacts):
    """Reads the LACP options of the ports. AOS does not show the default values."""

    RESOURCE = "lacp_interfaces"
    ARGSPEC = LacpInterfacesArgs
    SYSTEM = (("priority", "actor_system_priority"), ("address", "actor_system_id"))
    PARTNER = (
        ("system_address", "partner_admin_system_id"),
        ("system_priority", "partner_admin_system_priority"),
        ("key", "partner_admin_key"),
        ("port", "partner_admin_port"),
        ("port_priority", "partner_admin_port_priority"),
    )

    def parse(self, data):
        ports = []
        for item in super(LacpInterfacesFacts, self).parse(data):
            states = item.get("actor_admin_state", ["active", "timeout"])
            port = {
                "name": item["port"],
                "port_priority": item.get("actor_port_priority"),
                "mode": "active" if "active" in states else "passive",
                "rate": "fast" if "timeout" in states else "normal",
            }
            for option, names in (("system", self.SYSTEM), ("partner", self.PARTNER)):
                port[option] = dict((name, item[key]) for name, key in names if key in item) or None
            ports.append(port)
        return ports
