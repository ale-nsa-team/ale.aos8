# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 logging_global fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.logging_global.logging_global import (
    LoggingGlobalArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class LoggingGlobalFacts(Aos8FactsBase):
    """Reads the level of the console log. AOS shows only a level that is not info."""

    RESOURCE = "logging_global"
    ARGSPEC = LoggingGlobalArgs
    COMMAND = "show configuration snapshot system"

    def parse(self, data):
        found = re.search(r"(?m)^\s*swlog console level (\S+)\s*$", data)
        if not found:
            return {}
        level = found.group(1)
        return {"console": {"state": "disabled"} if level == "off" else {"severity": level}}
