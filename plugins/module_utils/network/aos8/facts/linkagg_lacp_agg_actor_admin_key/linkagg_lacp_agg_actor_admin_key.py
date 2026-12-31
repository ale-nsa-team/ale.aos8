# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 linkagg_lacp_agg_actor_admin_key fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.linkagg_lacp_agg_actor_admin_key.linkagg_lacp_agg_actor_admin_key import (
    LinkaggLacpAggActorAdminKeyArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.linkagg import (
    Aos8LinkaggFactsBase,
)


class LinkaggLacpAggActorAdminKeyFacts(Aos8LinkaggFactsBase):
    """The aos8 linkagg_lacp_agg_actor_admin_key fact class"""

    RESOURCE = "linkagg_lacp_agg_actor_admin_key"
    ARGSPEC = LinkaggLacpAggActorAdminKeyArgs
    KIND = "lacp agg"
    ATTRIBUTES = (("actor_admin_key", "actor admin-key", int),)
