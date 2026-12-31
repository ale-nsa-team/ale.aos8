# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_linkagg_lacp_agg_size config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.linkagg import (
    Aos8LinkaggGroupBase,
)


class LinkaggLacpAggSize(Aos8LinkaggGroupBase):
    """The aos8_linkagg_lacp_agg_size config class"""

    RESOURCE = "linkagg_lacp_agg_size"
    KIND = "lacp agg"
    ATTRIBUTES = (
        ("name", "name"),
        ("actor_admin_key", "actor admin-key"),
        ("actor_system_priority", "actor system-priority"),
        ("actor_system_id", "actor system-id"),
        ("partner_system_id", "partner system-id"),
        ("partner_system_priority", "partner system-priority"),
        ("partner_admin_key", "partner admin-key"),
    )
