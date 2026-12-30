# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 service_spb fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_spb.service_spb import (
    ServiceSpbArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service import (
    Aos8ServiceFactsBase,
    words,
)


class ServiceSpbFacts(Aos8ServiceFactsBase):
    """The aos8 service_spb fact class"""

    RESOURCE = "service_spb"
    ARGSPEC = ServiceSpbArgs
    WORDS = {
        "multicast-mode": "multicast_mode",
        "vlan-xlation": "vlan_xlation",
        "admin-state": "admin_state",
        "pseudo-wire": "e_line",
        "e-tree": "e_tree",
    }

    def parse(self, data):
        services = []
        pattern = r"spb isid (?P<isid>\d+) bvlan (?P<bvlan>\d+)(?P<text>.*)"
        for entry in self.lines(pattern, data):
            entry.update(words(entry.pop("text", ""), self.WORDS))
            for name, value in (("e_line", "e-line"), ("e_tree", "e-tree")):
                if entry.pop(name, None) == "enable":
                    entry["service_type"] = value
            # AOS shows the administrative state only when it is disabled
            entry.setdefault("admin_state", "enable")
            services.append(entry)
        return services
