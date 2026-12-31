# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 vrrp_interfaces fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.vrrp_interfaces.vrrp_interfaces import (
    VrrpInterfacesArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.vrrp import COMMAND


class VrrpInterfacesFacts(Aos8FactsBase):
    """Reads the IPv4 virtual routers of every VRF from the configuration snapshot"""

    RESOURCE = "vrrp_interfaces"
    ARGSPEC = VrrpInterfacesArgs
    COMMAND = COMMAND

    LINE = r'ip vrrp (?P<vrid>\d+) interface (?:"(?P<name>[^"]+)"|(?P<plain>\S+))(?P<text>.*)$'

    def parse(self, data):
        found = {}
        for entry in self.matches(self.LINE, data):
            interface = entry.get("name") or entry["plain"]
            key = (entry.get("vrf_name"), interface)
            item = found.setdefault(key, {"name": interface, "routers": {}})
            if key[0]:
                item["vrf"] = key[0]
            # AOS shows the administrative state only when it is enabled
            router = item["routers"].setdefault(
                entry["vrid"],
                {"vrid": entry["vrid"], "admin_state": "disable"},
            )
            self._read(entry.get("text", "").split(), router)
        result = []
        for item in found.values():
            item["virtual_routers"] = list(item.pop("routers").values())
            result.append(item)
        return result

    @staticmethod
    def _read(words, router):
        """The options of one line: AOS can show several ones on the same line."""
        previous = None
        for word in words:
            if word in ("preempt", "accept"):
                router[word] = previous != "no"
            elif previous == "version":
                router["version"] = word.lower().strip("v")
            elif previous in ("priority", "interval"):
                router[previous] = word
            elif previous == "admin-state":
                router["admin_state"] = word
            elif previous == "address":
                router.setdefault("addresses", []).append(word)
            previous = word
