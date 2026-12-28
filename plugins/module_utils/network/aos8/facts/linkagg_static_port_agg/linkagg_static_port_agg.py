# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 linkagg_static_port_agg fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.linkagg_static_port_agg.linkagg_static_port_agg import (
    LinkaggStaticPortAggArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.linkagg import (
    Aos8LinkaggFactsBase,
)


class LinkaggStaticPortAggFacts(Aos8LinkaggFactsBase):
    """The aos8 linkagg_static_port_agg fact class"""

    RESOURCE = "linkagg_static_port_agg"
    ARGSPEC = LinkaggStaticPortAggArgs
    KIND = "static port"
    ID = "port"
    ATTRIBUTES = (("agg_id", "agg", int),)
