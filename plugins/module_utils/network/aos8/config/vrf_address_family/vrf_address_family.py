# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_vrf_address_family config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    vrf_prefix,
)


class VrfAddressFamily(Aos8ResourceBase):
    """The aos8_vrf_address_family config class

    The configuration is a list of items: one for each export, one for each import and
    one for the distance.
    """

    RESOURCE = "vrf_address_family"
    DISTANCE = 210

    def flatten(self, config):
        items = []
        for entry in config or []:
            name = None if entry["name"] == "default" else entry["name"]
            # says that the VRF is in the task, also when it has nothing left
            items.append({"vrf_name": name, "kind": None})
            for family in entry.get("address_families") or []:
                export = family.get("export")
                if export is not None:
                    text = " to-all-vrfs" if export.get("to_all_vrfs") else ""
                    text += self._routes(export)
                    items.append({"vrf_name": name, "kind": "export", "source": None, "text": text})
                distance = family.get("distance")
                if distance is not None:
                    if not 1 <= distance <= 255:
                        self._module.fail_json(msg="distance goes from 1 to 255")
                    items.append({"vrf_name": name, "kind": "distance", "text": " %s" % distance})
                for value in family.get("import") or []:
                    items.append(
                        {
                            "vrf_name": name,
                            "kind": "import",
                            "source": self._source(value),
                            "text": self._routes(value),
                        },
                    )
        return items

    @staticmethod
    def _routes(value):
        return " route-map %s" % value["route_map"] if value.get("route_map") else " all-routes"

    def _source(self, value):
        found = [
            "%s %s" % (key, value[key])
            for key in ("vrf", "evi", "isid")
            if value.get(key) is not None
        ]
        if len(found) != 1:
            self._module.fail_json(msg="each import needs one of vrf, evi and isid")
        return found[0]

    def item_key(self, item):
        return (item["vrf_name"], item["kind"], item.get("source"))

    def item_scope(self, item):
        return item["vrf_name"]

    def comparable(self, item):
        return item.get("text")

    def matches_delete(self, want, have):
        return self.item_scope(want) == self.item_scope(have)

    def order(self, item):
        return [None, "export", "distance", "import"].index(item["kind"])

    def _command(self, item, remove=""):
        if item["kind"] == "distance":
            return "%sip route-pref import" % vrf_prefix(item)
        source = " " + item["source"] if item["source"] else ""
        return "%s%sip %s%s" % (vrf_prefix(item), remove, item["kind"], source)

    def set_commands(self, want, have):
        if not want["kind"]:
            return []
        if want["kind"] == "distance":
            known = have or {"text": " %s" % self.DISTANCE}
            return [self._command(want) + want["text"]] if want["text"] != known["text"] else []
        return (self.delete_commands(have) if have else []) + [self._command(want) + want["text"]]

    def delete_commands(self, have):
        if have["kind"] == "distance":
            return self.set_commands(dict(have, text=" %s" % self.DISTANCE), have)
        return [self._command(have, "no ")] if have["kind"] else []
