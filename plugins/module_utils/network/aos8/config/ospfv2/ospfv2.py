# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

"""
The aos8_ospfv2 config class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    dotted_area,
    quote,
    vrf_prefix,
)

ROUTER_ID = re.compile(r"(?!0\.0\.0\.0$)(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?!$)|$)){4}$")


class Ospfv2(Aos8ResourceBase):
    """The aos8_ospfv2 config class

    The configuration of each VRF is a list of items: the router ID, the areas, their
    interfaces, the timers, BFD, the administrative state and the redistribution.
    """

    RESOURCE = "ospfv2"
    NEEDS_VALUES = False
    # an area can only be removed once its interfaces have moved to another area
    DELETE_FIRST = False
    KINDS = ("vrf", "router", "area", "interface", "timers", "bfd", "admin", "redist")
    SPF = {"delay": 5, "hold": 10}
    # VRFs of the task, and the ones where it gives the redistribution
    vrfs = ()
    redistributing = ()
    # VRFs that the task can change: the default one is None
    named = ()
    AREA = {"type": "normal", "summary": "enable", "default_metric": True}

    def flatten(self, config):
        config = config or {}
        items = self._vrf_items(config, None)
        for entry in config.get("vrfs") or []:
            items.append({"kind": "vrf", "vrf_name": entry["vrf"]})
            items.extend(self._vrf_items(entry, entry["vrf"]))
        return items

    def _vrf_items(self, config, vrf):
        items = []
        if config.get("router_id"):
            items.append({"kind": "router", "router_id": config["router_id"]})
        for area in config.get("areas") or []:
            number = dotted_area(area["area_id"])
            item = {"kind": "area", "area_id": number}
            item.update((key, area[key]) for key in self.AREA if area.get(key) is not None)
            items.append(item)
            for interface in area.get("interfaces") or []:
                item = {"kind": "interface", "interface": interface["interface"], "area": number}
                if interface.get("admin_state"):
                    item["admin_state"] = interface["admin_state"]
                items.append(item)
        spf = (config.get("timers") or {}).get("spf") or {}
        spf = dict((key, value) for key, value in spf.items() if value is not None)
        if spf:
            items.append(dict(spf, kind="timers"))
        if config.get("bfd") is not None:
            items.append({"kind": "bfd", "bfd": config["bfd"]})
        if config.get("admin_state"):
            items.append({"kind": "admin", "admin_state": config["admin_state"]})
        for entry in config.get("redistribute") or []:
            values = dict((key, value) for key, value in entry.items() if value is not None)
            items.append(dict(values, kind="redist"))
        return [dict(item, vrf_name=vrf) for item in items]

    def item_key(self, item):
        name = item.get("area_id") or item.get("interface")
        if item["kind"] == "redist":
            name = (item["protocol"], item.get("route_map"))
        return (item["vrf_name"], item["kind"], name)

    def item_scope(self, item):
        return item["vrf_name"]

    def order(self, item):
        return self.KINDS.index(item["kind"])

    def comparable(self, item):
        if item["kind"] == "timers":
            return dict(self.SPF, **item)
        if item["kind"] == "area":
            return dict(self.AREA, **item)
        if item["kind"] == "redist":
            return item.get("admin_state", "enable")
        return super(Ospfv2, self).comparable(item)

    def validate(self, item):
        if item["kind"] == "router" and not ROUTER_ID.match(item["router_id"]):
            self._module.fail_json(msg="router_id %s is not an IPv4 address" % item["router_id"])
        if (
            item["kind"] == "area"
            and item.get("summary") == "disable"
            and item.get("type", "normal") == "normal"
        ):
            self._module.fail_json(
                msg="area %s: summary can only be disabled in a stub or nssa area"
                % item["area_id"],
            )
        if (
            item["kind"] == "area"
            and item.get("default_metric") is False
            and item.get("type", "normal") == "normal"
        ):
            self._module.fail_json(
                msg="area %s: default_metric is only possible in a stub or nssa area"
                % item["area_id"],
            )

    def build_commands(self, state, want, have):
        self.vrfs = set(item["vrf_name"] for item in want)
        # an empty list removes the redistribution: the items do not show it
        config = self._module.params.get("config") or {}
        self.redistributing = set(
            entry.get("vrf")
            for entry in [config] + (config.get("vrfs") or [])
            if entry.get("redistribute") is not None
        )
        self.named = set(self.vrfs)
        if not self.vrfs or any(
            value is not None for key, value in config.items() if key != "vrfs"
        ):
            self.named.add(None)
        if None in self.redistributing and state != "deleted":
            want = want + [{"kind": "vrf", "vrf_name": None}]
        if state == "deleted":
            # the name of a VRF stands for its whole configuration only when it is alone
            named = set(item["vrf_name"] for item in want if item["kind"] != "vrf")
            want = [item for item in want if item["kind"] != "vrf" or item["vrf_name"] not in named]
        if state == "merged":
            for item in want:
                if item["kind"] == "area" and item.get("type") == "normal":
                    item.setdefault("summary", "enable")
                    item.setdefault("default_metric", True)
        if state in ("replaced", "overridden"):
            areas = dict((self.item_key(item), item) for item in have if item["kind"] == "area")
            for item in want:
                if item.get("type") == "normal":
                    item.setdefault("default_metric", True)
                for key, value in areas.get(self.item_key(item), {}).items():
                    item.setdefault(key, value)
        return super(Ospfv2, self).build_commands(state, want, have)

    def is_protected(self, item):
        """What a task does not name stays: other VRFs, the timers, BFD, the redistribution."""
        if item["vrf_name"] not in self.named:
            return True
        if item["kind"] == "router":
            # AOS has no command that removes it
            return True
        if self.state == "deleted" or (
            item["kind"] == "redist" and item["vrf_name"] in self.redistributing
        ):
            return False
        return item["kind"] in ("timers", "bfd", "redist")

    def matches_delete(self, want, have):
        if want["kind"] == "vrf":
            return self.item_scope(want) == self.item_scope(have)
        return super(Ospfv2, self).matches_delete(want, have)

    def set_commands(self, want, have):
        known = bool(have)
        have = have or {}
        start = "%sip ospf " % vrf_prefix(want)
        if want["kind"] == "vrf":
            return []
        if want["kind"] == "router":
            return ["%sip router router-id %s" % (vrf_prefix(want), want["router_id"])]
        if want["kind"] == "redist":
            return ["%s admin-state %s" % (self._redist(want), want.get("admin_state", "enable"))]
        if want["kind"] == "area":
            return self._area_commands("%sarea %s" % (start, want["area_id"]), want, have, known)
        if want["kind"] == "admin":
            return ["%sadmin-state %s" % (start, want["admin_state"])]
        if want["kind"] == "bfd":
            if not known and not want["bfd"]:
                return []
            return ["%sbfd-state %s" % (start, "enable" if want["bfd"] else "disable")]
        if want["kind"] == "timers":
            new, old = self.comparable(want), self.comparable(dict(have, kind="timers"))
            text = "".join(
                " %s %s" % (key, new[key]) for key in ("delay", "hold") if new[key] != old[key]
            )
            return ["%sspf-timer%s" % (start, text)] if text else []
        commands = []
        base = "%sinterface %s" % (start, quote(want["interface"]))
        if not known:
            commands.append(base)
        if want["area"] != have.get("area"):
            commands.append("%s area %s" % (base, want["area"]))
        if want.get("admin_state") and want["admin_state"] != have.get("admin_state", "disable"):
            commands.append("%s admin-state %s" % (base, want["admin_state"]))
        return commands

    @staticmethod
    def _redist(item, remove=""):
        name = item.get("route_map")
        routes = "route-map %s" % quote(name) if name else "all-routes"
        values = (vrf_prefix(item), remove, item["protocol"], routes)
        return "%s%sip redist %s into ospf %s" % values

    def _area_commands(self, area, want, have, known):
        commands = [] if known else [area]
        new, old = self.comparable(want), self.comparable(dict(have, kind="area"))
        if new["type"] != old["type"]:
            commands.append("%s type %s" % (area, new["type"]))
        # AOS enables the summary again when the type goes back to normal
        if new["summary"] != old["summary"] and new["type"] != "normal":
            commands.append("%s summary %s" % (area, new["summary"]))
        # a new type has the default metric
        old_metric = old["default_metric"] or new["type"] != old["type"]
        if new["default_metric"] != old_metric and new["type"] != "normal":
            start, _ip, rest = area.rpartition("ip ospf ")
            remove = "" if new["default_metric"] else "no "
            commands.append("%s%sip ospf %s default-metric 0" % (start, remove, rest))
        return commands

    def delete_commands(self, have):
        prefix = vrf_prefix(have)
        if have["kind"] == "redist":
            return [self._redist(have, "no ")]
        if have["kind"] == "area":
            return ["%sno ip ospf area %s" % (prefix, have["area_id"])]
        if have["kind"] == "interface":
            return ["%sno ip ospf interface %s" % (prefix, quote(have["interface"]))]
        if have["kind"] == "timers":
            return self.set_commands(dict(self.SPF, kind="timers", vrf_name=have["vrf_name"]), have)
        if have["kind"] == "bfd":
            return ["%sip ospf bfd-state disable" % prefix] if have["bfd"] else []
        if have["kind"] == "admin" and have["admin_state"] == "enable":
            return ["%sip ospf admin-state disable" % prefix]
        return []

    def _whole_protocol(self, commands, have):
        """The removal for all-routes also removes the route maps of the same protocol."""
        for item in have:
            if item["kind"] != "redist" or item.get("route_map"):
                continue
            line = self._redist(item, "no ")
            if line not in commands:
                continue
            others = [
                other
                for other in have
                if other["kind"] == "redist"
                and other.get("route_map")
                and (other["vrf_name"], other["protocol"]) == (item["vrf_name"], item["protocol"])
            ]
            for other in others:
                removal = self._redist(other, "no ")
                if removal in commands:
                    commands.remove(removal)
                else:
                    again = "%s admin-state %s" % (self._redist(other), other["admin_state"])
                    commands.insert(commands.index(line) + 1, again)
            # what the task adds for this protocol goes after the removal
            start = "%sip redist %s into ospf " % (vrf_prefix(item), item["protocol"])
            place = commands.index(line)
            added = [text for text in commands[:place] if text.startswith(start)]
            commands = [text for text in commands[:place] if text not in added] + commands[place:]
            commands += [text for text in added if text not in commands]
        return commands

    def finalize(self, commands, want, have):
        commands = self._whole_protocol(commands, have)
        if commands and self.state != "deleted":
            loaded = set(item["vrf_name"] for item in have)
            for name in sorted((name or "" for name in self.vrfs - loaded), reverse=True):
                commands.insert(0, "%sip load ospf" % vrf_prefix({"vrf_name": name}))
        return commands
