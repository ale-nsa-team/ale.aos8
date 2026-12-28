# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 linkagg_lacp_agg_size fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.linkagg_lacp_agg_size.linkagg_lacp_agg_size import (
    LinkaggLacpAggSizeArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.linkagg import (
    Aos8LinkaggGroupFactsBase,
)


class LinkaggLacpAggSizeFacts(Aos8LinkaggGroupFactsBase):
    """The aos8 linkagg_lacp_agg_size fact class"""

    RESOURCE = "linkagg_lacp_agg_size"
    ARGSPEC = LinkaggLacpAggSizeArgs
    KIND = "lacp agg"
    ATTRIBUTES = (
        ("name", "name", str),
        ("actor_admin_key", "actor admin-key", int),
        ("actor_system_priority", "actor system-priority", int),
        ("actor_system_id", "actor system-id", str),
        ("partner_system_id", "partner system-id", str),
        ("partner_system_priority", "partner system-priority", int),
        ("partner_admin_key", "partner admin-key", int),
    )
