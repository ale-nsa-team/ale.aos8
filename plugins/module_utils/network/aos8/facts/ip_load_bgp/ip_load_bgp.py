# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_load_bgp fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_load_bgp.ip_load_bgp import (
    IpLoadBgpArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpLoadBgpFacts(Aos8FactsBase):
    """Reads whether BGP is loaded in the VRF of the task, or in the default VRF"""

    RESOURCE = "ip_load_bgp"
    ARGSPEC = IpLoadBgpArgs
    COMMAND = "show configuration snapshot bgp"

    def parse(self, data):
        config = self._module.params.get("config")
        config = config if isinstance(config, dict) else {}
        name = config.get("vrf_name")
        if config.get("default") or name == "default":
            name = None
        facts = {"enabled": False}
        prefix = r"(?:vrf default )?"
        if name:
            facts["vrf_name"] = name
            prefix = r'vrf "?%s"? ' % re.escape(name)
        if re.search(r"^\s*%sip load bgp\s*$" % prefix, data, re.M):
            facts["enabled"] = True
        return facts
