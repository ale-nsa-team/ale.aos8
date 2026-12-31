# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 vrf fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.vrf.vrf import (
    VrfArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class VrfFacts(Aos8FactsBase):
    """Reads the VRF instances from the configuration snapshot"""

    RESOURCE = "vrf"
    ARGSPEC = VrfArgs
    COMMAND = "show configuration snapshot chassis"

    LINE = re.compile(
        r'^\s*vrf create "?(?P<name>[^"\s]+)"? profile (?P<profile>max|low)(?P<no_vrrp> no-autoload-vrrp)?\s*$',
    )

    def parse(self, data):
        objs = []
        for line in data.splitlines():
            match = self.LINE.match(line)
            if match:
                objs.append(
                    {
                        "vrf_name": match.group("name"),
                        "create": True,
                        "profile": match.group("profile"),
                        "no_autoload_vrrp": bool(match.group("no_vrrp")),
                        "default": False,
                    },
                )
        return objs
