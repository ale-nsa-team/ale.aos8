# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_spb_ipvpn config class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
)


class SpbIpvpn(Aos8ResourceBase):
    """The aos8_spb_ipvpn config class

    The configuration is a list of items: one for each bind and one for each redistribution.
    """

    RESOURCE = "spb_ipvpn"
    KINDS = (None, "bind", "redist")

    def fail(self, text, *values):
        self._module.fail_json(msg=text % values)

    def flatten(self, config):
        items = []
        for entry in config or []:
            isid = entry["isid"]
            if not 256 <= isid <= 16777214:
                self.fail("isid %s: it goes from 256 to 16777214", isid)
            # says that the I-SID is in the task, also when it has nothing left
            items.append({"isid": isid, "kind": None})
            for family in entry.get("address_families") or []:
                for bind in family.get("binds") or []:
                    item = {"isid": isid, "kind": "bind", "source": "vrf %s" % bind["vrf"]}
                    item.update(gateway=bind["gateway"], route_map=bind.get("route_map"))
                    items.append(item)
                for value in family.get("redistribute") or []:
                    item = {"isid": isid, "kind": "redist", "source": self._source(value)}
                    items.append(dict(item, route_map=value.get("route_map")))
        return items

    def _source(self, value):
        found = [
            "source-%s %s" % (key, value[key])
            for key in ("vrf", "isid")
            if value.get(key) is not None
        ]
        if len(found) != 1:
            self.fail("each redistribution needs either vrf or isid")
        return found[0]

    def item_key(self, item):
        return (item["isid"], item["kind"], item.get("source"))

    def item_scope(self, item):
        return item["isid"]

    def comparable(self, item):
        return (item.get("gateway"), item.get("route_map"))

    def matches_delete(self, want, have):
        return self.item_scope(want) == self.item_scope(have)

    def order(self, item):
        return self.KINDS.index(item["kind"])

    @staticmethod
    def _start(item):
        """The part of the command that identifies a bind or a redistribution."""
        if item["kind"] == "bind":
            values = (item["source"], item["isid"], item["gateway"])
            return "spb ipvpn bind %s isid %s gateway %s" % values
        return "spb ipvpn redist %s destination-isid %s" % (item["source"], item["isid"])

    def set_commands(self, want, have):
        if not want["kind"]:
            return []
        name = want.get("route_map")
        if name and re.search(r"\s", name):
            self.fail("route_map '%s' cannot have a space in an L3 VPN", name)
        keyword = "import-route-map" if want["kind"] == "bind" else "route-map"
        routes = "%s %s" % (keyword, name) if name else "all-routes"
        return (self.delete_commands(have) if have else []) + [
            "%s %s" % (self._start(want), routes)
        ]

    def delete_commands(self, have):
        return ["no " + self._start(have)] if have["kind"] else []
