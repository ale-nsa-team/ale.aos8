# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_bgp_address_family config class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.bgp import (
    ACTIVATE,
    COMMAND,
    EVPN,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    vrf_prefix,
)


class BgpAddressFamily(Aos8ResourceBase):
    """The aos8_bgp_address_family config class

    The configuration is a list of items: one for each address family, and one for each neighbor.
    """

    RESOURCE = "bgp_address_family"

    def flatten(self, config):
        items = []
        for entry in (config or {}).get("address_family") or []:
            family = {"vrf_name": None if entry.get("vrf") == "default" else entry.get("vrf")}
            items.append(dict(family, neighbor=None, active=True))
            for neighbor in entry.get("neighbors") or []:
                active = neighbor.get("activate") is not False
                items.append(dict(family, neighbor=neighbor["neighbor_address"], active=active))
        return items

    def item_key(self, item):
        return (item["vrf_name"], item["neighbor"])

    def item_scope(self, item):
        return item["vrf_name"]

    def order(self, item):
        return 1 if item["neighbor"] else 0

    def comparable(self, item):
        return item["active"]

    def matches_delete(self, want, have):
        return self.item_scope(want) == self.item_scope(have)

    def build_commands(self, state, want, have):
        if self.state not in ("rendered", "deleted") and not self._module.check_mode:
            self._check_neighbors(want)
        return super(BgpAddressFamily, self).build_commands(state, want, have)

    def _check_neighbors(self, want):
        # the neighbor must exist before its attributes are set
        snapshot = self._connection.get(COMMAND) or ""
        for item in want:
            line = r"(?m)^\s*%sip bgp neighbor %s\s*$"
            if item["neighbor"] and not re.search(
                line % (vrf_prefix(item), re.escape(item["neighbor"])), snapshot
            ):
                self._module.fail_json(msg="BGP neighbor %s does not exist" % item["neighbor"])

    def _command(self, item, active):
        prefix = vrf_prefix(item)
        if item["neighbor"]:
            return ACTIVATE.command("%sip bgp neighbor %s" % (prefix, item["neighbor"]), active)
        return EVPN.command("%sip bgp" % prefix, active)

    def set_commands(self, want, have):
        if not have and not want["active"]:
            return []
        return [self._command(want, want["active"])]

    def delete_commands(self, have):
        return [self._command(have, False)]
