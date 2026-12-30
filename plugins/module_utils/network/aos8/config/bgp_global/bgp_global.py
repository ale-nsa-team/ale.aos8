# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_bgp_global config class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.bgp import (
    COMMAND,
    GLOBAL,
    NEIGHBOR,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    asplain,
    vrf_prefix,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.redistribute import (
    check_router_id,
    router_id_command,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.options import option_commands


class BgpGlobal(Aos8ResourceBase):
    """The aos8_bgp_global config class

    The configuration is a list of items: for each VRF, one for BGP, one for the router ID and
    one for each neighbor.
    """

    RESOURCE = "bgp_global"
    KINDS = ("router", "bgp", "neighbor")

    def flatten(self, config):
        items = []
        config = config or {}
        for entry in [config] + (config.get("vrfs") or []):
            vrf = entry.get("vrf")
            values = dict((key, value) for key, value in entry.items() if value is not None)
            neighbors = values.pop("neighbors", None) or []
            for key in ("vrf", "vrfs"):
                values.pop(key, None)
            if self.state == "deleted" and vrf and not values and not neighbors:
                # the name alone stands for the whole configuration of the VRF
                items.append({"kind": "bgp", "vrf_name": vrf, "whole": True})
            if values.get("router_id"):
                router = {"kind": "router", "router_id": values.pop("router_id")}
                items.append(dict(router, vrf_name=vrf))
            if values or neighbors:
                items.append(self._numbers(dict(values, kind="bgp", vrf_name=vrf)))
            for neighbor in neighbors:
                values = dict((key, value) for key, value in neighbor.items() if value is not None)
                values["peer_type"] = (
                    values.get("peer_type") == "fabric" if "peer_type" in values else None
                )
                if values.get("timers"):
                    values["timers"] = "%(keepalive)s %(holdtime)s" % values["timers"]
                items.append(self._numbers(dict(values, kind="neighbor", vrf_name=vrf)))
        return items

    @staticmethod
    def _numbers(item):
        for key in ("as_number", "remote_as", "evpn_fabric_as_number"):
            if item.get(key) is not None:
                item[key] = asplain(item[key])
        return dict((k, v) for k, v in item.items() if v is not None or k == "vrf_name")

    def item_key(self, item):
        return (item.get("vrf_name"), item["kind"], item.get("neighbor_address"))

    def item_scope(self, item):
        return item.get("vrf_name")

    def order(self, item):
        return self.KINDS.index(item["kind"])

    def comparable(self, item):
        if item["kind"] == "router":
            return item["router_id"]
        options = GLOBAL if item["kind"] == "bgp" else NEIGHBOR
        return dict((option.name, option.value(item)) for option in options)

    def validate(self, item):
        if item["kind"] == "router":
            check_router_id(self._module, item)
        if item.get("ebgp_multihop") is not None and item.get("ttl_security") is not None:
            self._module.fail_json(
                msg="ebgp_multihop and ttl_security are mutually exclusive for the neighbor %s"
                % item["neighbor_address"],
            )

    def matches_delete(self, want, have):
        if want.get("whole"):
            return want["vrf_name"] == have.get("vrf_name")
        return want["kind"] == "neighbor" and self.item_key(want) == self.item_key(have)

    def is_protected(self, item):
        # AOS has no command that removes the router ID
        return item["kind"] == "router"

    def build_commands(self, state, want, have):
        if state in ("replaced", "overridden"):
            numbers = dict(
                (item.get("vrf_name"), item.get("as_number"))
                for item in have
                if item["kind"] == "bgp"
            )
            for item in want:
                if item["kind"] == "bgp" and numbers.get(item.get("vrf_name")):
                    item.setdefault("as_number", numbers[item.get("vrf_name")])
        return super(BgpGlobal, self).build_commands(state, want, have)

    def _line(self, item):
        neighbor = " neighbor %s" % item["neighbor_address"] if item["kind"] == "neighbor" else ""
        return "%sip bgp%s" % (vrf_prefix(item), neighbor)

    def set_commands(self, want, have):
        if want["kind"] == "router":
            return [router_id_command(want)]
        line = self._line(want)
        if want["kind"] == "bgp":
            return option_commands(GLOBAL, line, want, have)
        return ([] if have else [line]) + option_commands(NEIGHBOR, line, want, have)

    def delete_commands(self, have):
        if have["kind"] == "neighbor":
            return ["%sno ip bgp neighbor %s" % (vrf_prefix(have), have["neighbor_address"])]
        return option_commands(GLOBAL, self._line(have), {}, have)

    def finalize(self, commands, want, have):
        """BGP is loaded first, disabled before the changes and enabled after them."""
        if self.state != "deleted" and commands:
            snapshot = "" if self.state == "rendered" else self._connection.get(COMMAND) or ""
            loaded = [line.strip() for line in snapshot.splitlines()]
            for name in sorted(set(item.get("vrf_name") or "" for item in want), reverse=True):
                load = "%sip load bgp" % vrf_prefix({"vrf_name": name})
                if load not in loaded:
                    commands.insert(0, load)

        def step(command):
            found = re.match(
                r"(?:vrf \S+ )?ip (?:(load) bgp|bgp admin-state (enable|disable))$", command
            )
            return (
                {"load": 0, "disable": 1, "enable": 3}[found.group(1) or found.group(2)]
                if found
                else 2
            )

        return sorted(commands, key=step)
