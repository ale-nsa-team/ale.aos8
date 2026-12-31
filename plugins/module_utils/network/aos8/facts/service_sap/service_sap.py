# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 service_sap fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_sap.service_sap import (
    ServiceSapArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service import (
    Aos8ServiceFactsBase,
    words,
)


class ServiceSapFacts(Aos8ServiceFactsBase):
    """The aos8 service_sap fact class"""

    RESOURCE = "service_sap"
    ARGSPEC = ServiceSapArgs

    def parse(self, data):
        saps = []
        pattern = r"sap (?:port (?P<port>[^:\s]+)|linkagg (?P<agg>\d+)):(?P<sap_id>\S+)(?P<text>.*)"
        for entry in self.lines(pattern, data):
            text = entry.pop("text", "")
            entry.update(words(text, {"stats": "stats", "admin-state": "admin_state"}))
            text = re.sub(r' description "[^"]*"', "", text)
            entry.setdefault("admin_state", "enable")
            if "vrf_name" in entry:
                entry["vrf"] = entry.pop("vrf_name")
            if "agg" in entry:
                entry["linkagg"] = {"agg_id": entry.pop("agg")}
            priority = re.search(r" un-trusted (\d)", text)
            if priority:
                entry.update(trusted="un-trusted", priority=priority.group(1))
            mss = re.search(r" tcp-mss (?:overlay-profile (spb|ethernet)|(\d+))", text)
            if mss:
                name, number = mss.groups()
                entry["tcp_mss"] = {"overlay_profile": name} if name else {"num": number}
            saps.append(entry)
        return saps
