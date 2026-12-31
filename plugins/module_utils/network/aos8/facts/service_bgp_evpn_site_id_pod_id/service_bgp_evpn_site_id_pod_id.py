# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 service_bgp_evpn_site_id_pod_id fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_bgp_evpn_site_id_pod_id.service_bgp_evpn_site_id_pod_id import (
    ServiceBgpEvpnSiteIdPodIdArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class ServiceBgpEvpnSiteIdPodIdFacts(Aos8FactsBase):
    """Reads the site and pod identifiers of the switch"""

    RESOURCE = "service_bgp_evpn_site_id_pod_id"
    ARGSPEC = ServiceBgpEvpnSiteIdPodIdArgs
    COMMAND = "show configuration snapshot svcmgr"

    def parse(self, data):
        pattern = r"service bgp-evpn site-id (?P<site_id>\S+) pod-id (?P<pod_id>\d+)"
        found = self.matches(pattern, data)
        return found[0] if found else {}
