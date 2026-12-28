# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 evpn_global fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.evpn_global.evpn_global import (
    EvpnGlobalArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class EvpnGlobalFacts(Aos8FactsBase):
    """Reads the place of the switch in the fabric. AOS does not show the default role."""

    RESOURCE = "evpn_global"
    ARGSPEC = EvpnGlobalArgs
    COMMAND = "show configuration snapshot svcmgr"

    def parse(self, data):
        result = {"node_type": "leaf"}
        site = r"service bgp-evpn site-id (?P<site_id>\S+) pod-id (?P<pod_id>\d+)"
        for pattern in (r"service bgp-evpn node-type (?P<node_type>\S+)", site):
            for entry in self.matches(pattern, data):
                result.update(entry)
        return result
