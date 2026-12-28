# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_bfd_echo_interval fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_bfd_echo_interval.ip_bfd_echo_interval import (
    IpBfdEchoIntervalArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpBfdEchoIntervalFacts(Aos8FactsBase):
    """Reads the BFD minimum echo receive interval from the configuration snapshot, which leaves out the default value"""

    RESOURCE = "ip_bfd_echo_interval"
    ARGSPEC = IpBfdEchoIntervalArgs
    COMMAND = "show configuration snapshot bfd"
    DEFAULT = 300

    def parse(self, data):
        match = re.search(r"^ip bfd echo-interval (\d+)", data, re.M)
        return {"echo_interval": int(match.group(1)) if match else self.DEFAULT}
