# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_service_bgp_evpn_site_id_pod_id config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
)


class ServiceBgpEvpnSiteIdPodId(Aos8ResourceBase):
    """The aos8_service_bgp_evpn_site_id_pod_id config class"""

    RESOURCE = "service_bgp_evpn_site_id_pod_id"

    def flatten(self, config):
        return super(ServiceBgpEvpnSiteIdPodId, self).flatten([config] if config else [])

    def item_key(self, item):
        return self.RESOURCE

    def validate(self, item):
        if item.get("site_id") is None or item.get("pod_id") is None:
            self._module.fail_json(msg="site_id and pod_id are both needed")

    def set_commands(self, want, have):
        new = "service bgp-evpn site-id %s pod-id %s" % (want["site_id"], want["pod_id"])
        return (self.delete_commands(have) if have else []) + [new]

    def delete_commands(self, have):
        return ["no service bgp-evpn site-id"]
