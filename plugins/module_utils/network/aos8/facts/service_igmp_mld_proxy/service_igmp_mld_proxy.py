# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 service_igmp_mld_proxy fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_igmp_mld_proxy.service_igmp_mld_proxy import (
    ServiceIgmpMldProxyArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service import (
    Aos8ServiceFactsBase,
    words,
)


class ServiceIgmpMldProxyFacts(Aos8ServiceFactsBase):
    """The aos8 service_igmp_mld_proxy fact class"""

    RESOURCE = "service_igmp_mld_proxy"
    ARGSPEC = ServiceIgmpMldProxyArgs
    WORDS = {
        "igmp-proxy": "igmp_proxy",
        "mld-proxy": "mld_proxy",
        "smet-capability": "smet_capability",
        "smet-on-multihome": "smet_on_multihome",
    }

    def parse(self, data):
        services = []
        for entry in self.lines(r"igmp-mld-proxy enable(?P<text>.*)", data):
            entry.update(words(entry.pop("text", ""), self.WORDS), igmp_mld_proxy="enable")
            services.append(entry)
        return services
