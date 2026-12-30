# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_vrrp_interfaces config class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    quote,
    vrf_prefix,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.vrrp import (
    COMMAND,
    DEFAULTS,
    INTERFACES,
    VRFS,
    option_text,
)


ADDRESS = re.compile(r"(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?!$)|$)){4}$")
# interval: smallest value, highest value, step
INTERVAL = {2: (100, 25500, 100), 3: (10, 4090, 10)}


class VrrpInterfaces(Aos8ResourceBase):
    """The aos8_vrrp_interfaces config class

    The configuration is a list of items, one for each virtual router. An interface that is given
    without a virtual router is an item too: it stands for all of them.
    """

    RESOURCE = "vrrp_interfaces"

    def flatten(self, config):
        items = []
        for entry in config or []:
            vrf = entry.get("vrf")
            interface = {"name": entry["name"], "vrf_name": None if vrf == "default" else vrf}
            routers = entry.get("virtual_routers") or []
            if not routers:
                items.append(dict(interface, vrid=None))
            for router in routers:
                values = dict((key, value) for key, value in router.items() if value is not None)
                items.append(dict(values, **interface))
        return items

    def item_key(self, item):
        return self.item_scope(item) + (item["vrid"],)

    def item_scope(self, item):
        return (item["vrf_name"], item["name"])

    def comparable(self, item):
        values = dict((name, item.get(name, value)) for name, value in DEFAULTS)
        values["admin_state"] = item.get("admin_state", "disable")
        return dict(values, addresses=sorted(item.get("addresses") or []))

    def matches_delete(self, want, have):
        if want["vrid"] is None:
            return self.item_scope(want) == self.item_scope(have)
        return self.item_key(want) == self.item_key(have)

    def validate(self, item):
        if item["vrid"] is None:
            return
        name = "virtual router %s of the interface %s" % (item["vrid"], item["name"])
        version = item.get("version", 2)
        low, high, step = INTERVAL[version]
        interval = item.get("interval", 100)
        problem = None
        if not 1 <= item["vrid"] <= 255:
            problem = "vrid is a number from 1 to 255"
        elif not 1 <= item.get("priority", 100) <= 255:
            problem = "priority is a number from 1 to 255"
        elif not low <= interval <= high or interval % step:
            values = (version, step, low, high)
            problem = "with version %s, interval is a multiple of %s from %s to %s" % values
        elif version == 2 and item.get("accept") is not None:
            problem = "accept needs version 3"
        elif (
            item.get("admin_state") == "enable"
            and not item.get("addresses")
            and self.state != "rendered"
        ):
            problem = "admin_state enable needs an address"
        for address in item.get("addresses") or []:
            if not ADDRESS.match(address):
                problem = "%s is not an IPv4 address" % address
        if problem:
            self._module.fail_json(msg="%s: %s" % (name, problem))

    def build_commands(self, state, want, have):
        used = {}
        for item in want:
            key = (item["vrf_name"], item["vrid"])
            if item["vrid"] is not None and key in used:
                names = (item["vrid"], used[key], item["name"])
                self._module.fail_json(
                    msg="vrid %s is given twice, for %s and %s: it can only be on one interface of a VRF"
                    % names,
                )
            used[key] = item["name"]
        if state != "deleted":
            current = dict((self.item_key(item), item) for item in have)
            for item in want:
                if item["vrid"] is not None:
                    self._complete(item, current.get(self.item_key(item)))
        return super(VrrpInterfaces, self).build_commands(state, want, have)

    def _complete(self, item, known):
        """What the task leaves out and that depends on the switch."""
        if self.state == "rendered":
            return
        known = known or {}
        version = item.get("version", known.get("version", 2) if self.state == "merged" else 2)
        if self.state == "merged":
            old = known.get("addresses") or []
            new = [address for address in item.get("addresses") or [] if address not in old]
            item["addresses"] = old + new
            if version != known.get("version", version):
                # AOS changes the interval with the version, and accept is for version 3
                item.setdefault("interval", 100)
                known.pop("accept", None)
        else:
            item.setdefault("admin_state", known.get("admin_state", "disable"))
            for name, value in DEFAULTS:
                if name != "accept" or version == 3:
                    item.setdefault(name, value)
        if item.get("priority") == 255:
            if known.get("priority") != 255 and self._owner(item) is False:
                self._module.fail_json(
                    msg="virtual router %s: priority 255 is only for the switch that has the virtual "
                    "address on the interface %s" % (item["vrid"], item["name"]),
                )
        elif (known.get("priority"), known.get("admin_state")) == (255, "enable"):
            # AOS gives 255 to the switch that has the address, whatever the task says
            if "priority" in item and self._owner(item):
                item["priority"] = 255

    def _owner(self, item):
        """Says if the interface has one of the virtual addresses, None when it does not exist."""
        start = "%sip interface %s address " % (vrf_prefix(item), quote(item["name"]))
        for line in (self._connection.get(INTERFACES) or "").splitlines():
            if line.strip().startswith(start):
                address = line.strip().replace(start, "", 1).split()[0]
                return address in (item.get("addresses") or [])
        return None

    @staticmethod
    def _line(item):
        return "%sip vrrp %s interface %s" % (vrf_prefix(item), item["vrid"], quote(item["name"]))

    def set_commands(self, want, have):
        if want["vrid"] is None:
            return []
        line = self._line(want)
        old = have or {}
        # AOS creates the virtual router first, then checks each option with the version that it has
        options, commands = "", [] if have else [line]
        for name, default in DEFAULTS:
            value = want.get(name, default)
            # a new virtual router starts with the default values of the switch
            changed = value != old.get(name, default) if have else name in want
            if have and want.get("version", 2) != old.get("version", 2):
                # AOS changes the interval, and does not show accept with version 2
                changed = changed or name == "interval" or (name, want["version"]) == ("accept", 3)
            if changed and name == "version":
                commands.append("%s %s" % (line, option_text(name, value)))
            elif changed:
                options += " " + option_text(name, value)
        commands += [line + options] if options else []
        wanted, known = want.get("addresses") or [], old.get("addresses") or []
        commands += [
            "%s address %s" % (line, address) for address in wanted if address not in known
        ]
        commands += [
            "%s no address %s" % (line, address) for address in known if address not in wanted
        ]
        enabled = old.get("admin_state") == "enable"
        enable = want.get("admin_state") == "enable"
        if enabled and (commands or not enable):
            commands.insert(0, line + " admin-state disable")
        if enable and (commands or not enabled):
            commands.append(line + " admin-state enable")
        return commands

    def delete_commands(self, have):
        line = self._line(dict(have, vrf_name=None))
        return ["%sno %s" % (vrf_prefix(have), line)]

    def finalize(self, commands, want, have):
        """Load VRRP in the VRFs where AOS does not load it, before their first virtual router."""
        known = set(item["vrf_name"] for item in have)
        new = set(item["vrf_name"] for item in want if item["vrid"] is not None) - known - {None}
        if self.state in ("deleted", "rendered") or not new:
            return commands
        shown = self._connection.get(COMMAND) or ""
        created = self._connection.get(VRFS) or ""
        loads = []
        for name in sorted(new):
            load = "vrf %s ip load vrrp" % name
            line = r"(?m)^\s*vrf create \"?%s\"? (?P<options>.*)$" % re.escape(name)
            options = re.search(line, created)
            options = options.group("options") if options else ""
            if "no-autoload-vrrp" in options:
                # the option of the VRF says that it has no VRRP
                self._module.fail_json(msg="the VRF %s is created without VRRP" % name)
            if "profile low" in options and load not in shown:
                loads.append(load)
        return loads + commands
