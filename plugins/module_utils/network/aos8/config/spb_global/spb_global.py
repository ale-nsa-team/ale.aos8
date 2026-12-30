# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_spb_global config class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    quote,
)


class SpbGlobal(Aos8ResourceBase):
    """The aos8_spb_global config class

    The settings are compared as one flat dictionary, and the B-VLANs one by one.
    """

    RESOURCE = "spb_global"
    NEEDS_VALUES = False
    # value of each setting when AOS does not show it
    DEFAULTS = {
        "admin_state": "disable",
        "control_bvlan": None,
        "bridge_priority": 32768,
        "area_address": "0.0.0",
        "source_id": "auto",
        "control_address": "alll1",
        "spf_initial_wait": 100,
        "spf_second_wait": 300,
        "spf_max_wait": 1000,
        "lsp_initial_wait": 0,
        "lsp_second_wait": 300,
        "lsp_max_wait": 1000,
        "graceful_restart_enabled": True,
        "graceful_restart_helper": True,
        "rapid_lsp_converge_enabled": True,
        "rapid_lsp_converge_isid": 16776961,
        "load_balance": False,
        "overload": False,
        "overload_on_boot_enabled": False,
        "overload_on_boot_timeout": None,
    }
    # they do not change when a task with replaced or overridden leaves them out
    KEPT = (
        "admin_state",
        "control_bvlan",
        "graceful_restart_enabled",
        "graceful_restart_helper",
        "load_balance",
        "overload",
    )
    # AOS changes them only while SPB is disabled
    STOPPED = (
        ("control_bvlan", "control_bvlan"),
        ("graceful_restart_enabled", "graceful_restart"),
        ("graceful_restart_helper", "graceful_restart"),
        ("load_balance", "load_balance"),
    )
    RANGES = {
        "bridge_priority": (0, 65535),
        "spf_initial_wait": (10, 100000),
        "spf_second_wait": (1, 100000),
        "spf_max_wait": (1000, 120000),
        "lsp_initial_wait": (0, 100000),
        "lsp_second_wait": (1, 100000),
        "lsp_max_wait": (1000, 120000),
        "rapid_lsp_converge_isid": (256, 16777214),
        "overload_on_boot_timeout": (60, 1800),
    }
    SIMPLE = (
        ("bridge_priority", "bridge-priority"),
        ("area_address", "area-address"),
        ("source_id", "source-id"),
        ("control_address", "control-address"),
    )

    def fail(self, text, *values):
        self._module.fail_json(msg=text % values)

    def flatten(self, config):
        return [config] if config else []

    def settings(self, config):
        """The settings of a configuration, without the B-VLANs, in one flat dictionary."""
        flat = {}
        for name, value in config.items():
            if name == "timers":
                for timer, times in value.items():
                    flat.update(("%s_%s" % (timer, key), time) for key, time in times.items())
            elif isinstance(value, dict):
                flat.update(("%s_%s" % (name, key), text) for key, text in value.items())
            elif name != "bvlans":
                flat[name] = value
        flat = dict((name, value) for name, value in flat.items() if value is not None)
        if flat.get("overload_on_boot_enabled") is False:
            flat["overload_on_boot_timeout"] = None
        return self.checked(flat)

    def checked(self, flat):
        for name, (low, high) in self.RANGES.items():
            if flat.get(name) is not None and not low <= flat[name] <= high:
                self.fail("%s goes from %s to %s", name, low, high)
        if "area_address" in flat:
            if not re.match(r"\d+\.\d+\.\d+$", flat["area_address"]):
                self.fail("area_address has three numbers, for example 49.0.1")
            numbers = flat["area_address"].split(".")
            flat["area_address"] = ".".join(str(int(number)) for number in numbers)
        if flat.get("source_id", "auto") != "auto":
            if not re.match(r"[0-9a-fA-F]{1,2}(-[0-9a-fA-F]{1,2}){2}$", flat["source_id"]):
                self.fail("source_id has three hexadecimal numbers, for example 00-2a-1d")
            # the form of AOS has no zero in front
            numbers = flat["source_id"].split("-")
            flat["source_id"] = "-".join("%x" % int(number, 16) for number in numbers)
        return flat

    def bvlans(self, config):
        """The B-VLANs by number."""
        found = {}
        for entry in config.get("bvlans") or []:
            entry = dict((name, value) for name, value in entry.items() if value is not None)
            number = entry["bvlan_id"]
            if not 2 <= number <= 4094:
                self.fail("bvlan_id %s: it goes from 2 to 4094", number)
            if not 1 <= entry.get("ect_id", 1) <= 16:
                self.fail("B-VLAN %s: ect_id goes from 1 to 16", number)
            found[number] = entry
        return found

    def build_commands(self, state, want, have):
        want, have = want[0] if want else {}, have[0] if have else {}
        old = dict(self.DEFAULTS, **self.settings(have))
        # an overload with a time limit is neither on nor off
        if have and "overload" not in have:
            old["overload"] = None
        given, old_bvlans, bvlans = self.settings(want), self.bvlans(have), self.bvlans(want)
        if state == "deleted":
            new = dict((name, self.DEFAULTS[name]) for name in (given if want else old))
            if not want and old["overload"] is None:
                # it ends by itself, or the switch does not have it
                del new["overload"]
            new = dict(old, **new)
            # it goes with its B-VLAN
            new["control_bvlan"] = old["control_bvlan"]
            removed = [number for number in old_bvlans if not want or number in bvlans]
            bvlans = {}
        else:
            self.same_ect(bvlans)
            base = old
            if state != "merged":
                kept = dict((name, old[name]) for name in self.KEPT)
                base = dict(self.DEFAULTS, **kept)
            new = dict(base, **given)
            listed = (self._module.params.get("config") or {}).get("bvlans") is not None
            whole = state != "merged" and listed
            removed = [number for number in old_bvlans if whole and number not in bvlans]
        for part in (old, new):
            part["graceful_restart_helper"] &= part["graceful_restart_enabled"]
        self.check(new, old, removed)

        start = "spb isis "
        commands = []
        if old["admin_state"] == "enable" and new["admin_state"] == "disable":
            commands.append(start + "admin-state disable")
        whole = state in ("replaced", "overridden")
        for number in sorted(bvlans):
            commands.extend(self.bvlan(bvlans[number], old_bvlans.get(number), whole))
        if new["control_bvlan"] != old["control_bvlan"]:
            commands.append(start + "control-bvlan %s" % new["control_bvlan"])
        for text in self.protocol(new, old):
            # the command that removes a setting has "no" in front
            word, _space, rest = text.partition(" ")
            commands.append("no %s%s" % (start, rest) if word == "no" else start + text)
        commands.extend("no spb bvlan %s" % number for number in sorted(removed))
        commands.extend(self.switches(new, old, start))
        if old["admin_state"] == "disable" and new["admin_state"] == "enable":
            commands.append(start + "admin-state enable")
        return commands

    def same_ect(self, bvlans):
        known = {}
        for number, entry in sorted(bvlans.items()):
            other = known.setdefault(entry.get("ect_id", -number), number)
            if other != number:
                self.fail("B-VLANs %s and %s have the same ect_id", other, number)

    def check(self, new, old, removed):
        """What AOS refuses, before the first command is sent."""
        for timer in ("spf", "lsp"):
            for name in ("initial_wait", "second_wait"):
                if new["%s_%s" % (timer, name)] > new[timer + "_max_wait"]:
                    self.fail("timers.%s: %s is longer than max_wait", timer, name)
        if self.state == "rendered" or new["admin_state"] == "disable":
            return
        if old["admin_state"] == "enable":
            for name, option in self.STOPPED:
                if new[name] != old[name]:
                    self.fail(
                        "%s can change only while SPB is disabled. "
                        "Set admin_state to disable, change it, then enable SPB again",
                        option,
                    )
            if new["control_bvlan"] in removed:
                self.fail(
                    "B-VLAN %s is the control B-VLAN. It cannot be removed while SPB is enabled",
                    new["control_bvlan"],
                )
        elif new["control_bvlan"] in removed + [None]:
            self.fail("admin_state enable needs control_bvlan")

    @staticmethod
    def bvlan(want, have, whole):
        """The commands for one B-VLAN."""
        number = want["bvlan_id"]
        start = "spb bvlan %s" % number
        default = {"name": "VLAN %s" % number, "admin_state": "enable"}
        old = dict(default, **(have or {}))
        new = dict(default if whole else old, **want)
        texts = []
        if new["admin_state"] != old["admin_state"]:
            texts.append(" admin-state %s" % new["admin_state"])
        if new["name"] != old["name"]:
            texts.append(" name %s" % quote(new["name"]))
        commands = [start + text for text in texts] if have else [start + "".join(texts)]
        if want.get("ect_id") and want["ect_id"] != old.get("ect_id"):
            commands.append("spb isis bvlan %s ect-id %s" % (number, want["ect_id"]))
        return commands

    def protocol(self, new, old):
        """The settings that have a value, and the ones that need several commands."""
        texts = [
            "%s %s" % (keyword, new[name])
            for name, keyword in self.SIMPLE
            if new[name] != old[name]
        ]
        for timer in ("spf", "lsp"):
            names = ["%s_%s_wait" % (timer, key) for key in ("initial", "second", "max")]
            changed = [name for name in names if new[name] != old[name]]
            text = "%s-wait" % timer
            # without a value, the command puts the three times back to their default value
            if any(new[name] != self.DEFAULTS[name] for name in names):
                words = ("%s-wait %s" % (name.split("_")[1], new[name]) for name in changed)
                text += " " + " ".join(words)
            if changed:
                texts.append(text)
        texts.extend(self.graceful_restart(new, old))
        texts.extend(self.rapid_lsp_converge(new, old))
        return texts

    @staticmethod
    def graceful_restart(new, old):
        enabled, helper = "graceful_restart_enabled", "graceful_restart_helper"
        texts, known = [], old[helper]
        if new[enabled] != old[enabled]:
            texts.append("graceful-restart" if new[enabled] else "no graceful-restart")
            # AOS changes the helper with it
            known = new[enabled]
        if new[helper] != known:
            texts.append("graceful-restart helper %s" % ("enable" if new[helper] else "disable"))
        return texts

    @staticmethod
    def rapid_lsp_converge(new, old):
        """AOS changes the I-SID only when it is disabled, and enables it again by itself."""
        enabled, isid = "rapid_lsp_converge_enabled", "rapid_lsp_converge_isid"
        texts, known, start = [], old[enabled], "rapid-lsp-converge "
        if new[isid] != old[isid]:
            if known:
                texts.append(start + "admin-state disable")
            texts.append(start + "isid %s" % new[isid])
            known = True
        if new[enabled] != known:
            texts.append(start + "admin-state %s" % ("enable" if new[enabled] else "disable"))
        return texts

    @staticmethod
    def switches(new, old, start):
        """The settings that a command turns on, and the same command with "no" turns off."""
        commands = []
        if new["load_balance"] != old["load_balance"]:
            commands.append("%s%sload-balance" % ("" if new["load_balance"] else "no ", start))
        enabled, timeout = "overload_on_boot_enabled", "overload_on_boot_timeout"
        if (new[enabled], new[timeout]) != (old[enabled], old[timeout]):
            if old[enabled] and not (new[enabled] and new[timeout]):
                commands.append("no %soverload-on-boot" % start)
            if new[enabled]:
                text = " timeout %s" % new[timeout] if new[timeout] else ""
                commands.append("%soverload-on-boot%s" % (start, text))
        if new["overload"] != old["overload"]:
            commands.append("%s%soverload" % ("" if new["overload"] else "no ", start))
        return commands
