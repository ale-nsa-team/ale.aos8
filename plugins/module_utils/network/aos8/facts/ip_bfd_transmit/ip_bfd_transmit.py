# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ip_bfd_transmit fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_bfd_transmit.ip_bfd_transmit import (
    IpBfdTransmitArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class IpBfdTransmitFacts(Aos8FactsBase):
    """Reads the BFD transmit interval from the configuration snapshot, which leaves out the default value"""

    RESOURCE = "ip_bfd_transmit"
    ARGSPEC = IpBfdTransmitArgs
    COMMAND = "show configuration snapshot bfd"
    DEFAULT = 300

    def parse(self, data):
        match = re.search(r"^ip bfd transmit (\d+)", data, re.M)
        return {"transmit_interval": int(match.group(1)) if match else self.DEFAULT}
