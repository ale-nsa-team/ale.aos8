# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 linkagg_static_agg_size fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.linkagg_static_agg_size.linkagg_static_agg_size import (
    LinkaggStaticAggSizeArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.linkagg import (
    Aos8LinkaggGroupFactsBase,
)


class LinkaggStaticAggSizeFacts(Aos8LinkaggGroupFactsBase):
    """The aos8 linkagg_static_agg_size fact class"""

    RESOURCE = "linkagg_static_agg_size"
    ARGSPEC = LinkaggStaticAggSizeArgs
    KIND = "static agg"
    ATTRIBUTES = (("name", "name", str),)
