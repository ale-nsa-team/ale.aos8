# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 linkagg_lacp_port_actor_system_id fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.linkagg_lacp_port_actor_system_id.linkagg_lacp_port_actor_system_id import (
    LinkaggLacpPortActorSystemIdArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.linkagg import (
    Aos8LinkaggFactsBase,
)


class LinkaggLacpPortActorSystemIdFacts(Aos8LinkaggFactsBase):
    """The aos8 linkagg_lacp_port_actor_system_id fact class"""

    RESOURCE = "linkagg_lacp_port_actor_system_id"
    ARGSPEC = LinkaggLacpPortActorSystemIdArgs
    KIND = "lacp port"
    ID = "port"
    ATTRIBUTES = (("actor_system_id", "actor system-id", str),)
