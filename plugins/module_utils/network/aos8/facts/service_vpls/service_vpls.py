# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 service_vpls fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_vpls.service_vpls import (
    ServiceVplsArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service import (
    Aos8ServiceFactsBase,
    words,
)


class ServiceVplsFacts(Aos8ServiceFactsBase):
    """The aos8 service_vpls fact class"""

    RESOURCE = "service_vpls"
    ARGSPEC = ServiceVplsArgs
    WORDS = {
        "signaling": "signaling",
        "ve-id": "ve_id",
        "service-mtu": "service_mtu",
        "stats": "stats",
        "admin-state": "admin_state",
    }

    def parse(self, data):
        services = []
        for entry in self.lines(r"vpls vplsid (?P<vpls_id>\d+)(?P<text>.*)", data):
            entry.update(words(entry.pop("text", ""), self.WORDS))
            # AOS shows the administrative state only when it is disabled
            entry.setdefault("admin_state", "enable")
            services.append(entry)
        return services
