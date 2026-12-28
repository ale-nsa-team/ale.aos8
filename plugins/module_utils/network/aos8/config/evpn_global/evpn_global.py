# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_evpn_global config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
)


class EvpnGlobal(Aos8ResourceBase):
    """The aos8_evpn_global config class"""

    RESOURCE = "evpn_global"
    REMOVE_SITE = "no service bgp-evpn site-id"

    def flatten(self, config):
        return super(EvpnGlobal, self).flatten([config] if config else [])

    def item_key(self, item):
        return self.RESOURCE

    def comparable(self, item):
        return (item.get("node_type", "leaf"), item.get("site_id"), item.get("pod_id"))

    def matches_delete(self, want, have):
        return True

    def validate(self, item):
        if (item.get("site_id") is None) != (item.get("pod_id") is None):
            self._module.fail_json(msg="site_id and pod_id go together")

    def set_commands(self, want, have):
        node, site, pod = self.comparable(want)
        old_node, old_site, old_pod = self.comparable(have or {})
        commands = []
        if (site, pod) != (old_site, old_pod) and old_site:
            commands.append(self.REMOVE_SITE)
        if node != old_node:
            commands.append("service bgp-evpn node-type %s" % node)
        if (site, pod) != (old_site, old_pod) and site:
            commands.append("service bgp-evpn site-id %s pod-id %s" % (site, pod))
        return commands

    def delete_commands(self, have):
        return self.set_commands({}, have)
