# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_router_router_id fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_router_router_id.ip_router_router_id import (
    IpRouterRouterIdArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpRouterRouterIdFacts(Aos8FactsBase):
    """Reads the router ID of the default VRF from the configuration snapshot"""

    RESOURCE = "ip_router_router_id"
    ARGSPEC = IpRouterRouterIdArgs
    COMMAND = "show configuration snapshot ip-routing"

    LINE = re.compile(r"^\s*(?:vrf default )?ip router router-id (\S+)\s*$", re.M)

    def parse(self, data):
        match = self.LINE.search(data)
        return {"router_id": match.group(1)} if match else {}
