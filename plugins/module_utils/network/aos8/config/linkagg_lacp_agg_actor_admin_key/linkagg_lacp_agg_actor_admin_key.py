# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_linkagg_lacp_agg_actor_admin_key config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.linkagg import (
    Aos8LinkaggAttributeBase,
)


class LinkaggLacpAggActorAdminKey(Aos8LinkaggAttributeBase):
    """The aos8_linkagg_lacp_agg_actor_admin_key config class"""

    RESOURCE = "linkagg_lacp_agg_actor_admin_key"
    KIND = "lacp agg"
    ATTRIBUTES = (("actor_admin_key", "actor admin-key"),)
