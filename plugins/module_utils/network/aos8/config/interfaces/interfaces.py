# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_interfaces config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    quote,
)


class Interfaces(Aos8ResourceBase):
    """The aos8_interfaces config class"""

    RESOURCE = "interfaces"
    # option, keyword of AOS and value that AOS does not show
    SETTINGS = (
        ("description", "alias", ""),
        ("negotiate_auto", "autoneg", True),
        ("duplex", "duplex", "auto"),
        ("speed", "speed", "auto"),
        ("mtu", "max-frame-size", 9216),
        ("enabled", "admin-state", True),
    )

    def flatten(self, config):
        return [dict((k, v) for k, v in item.items() if v is not None) for item in config or []]

    def item_key(self, item):
        return item["name"]

    def comparable(self, item):
        return [item.get(name, default) for name, _keyword, default in self.SETTINGS]

    def validate(self, item):
        if len(item.get("description", "")) > 64:
            self._module.fail_json(msg="%s: description has more than 64 characters" % item["name"])
        if not 1518 <= item.get("mtu", 9216) <= 9216:
            self._module.fail_json(msg="%s: mtu goes from 1518 to 9216" % item["name"])

    def build_commands(self, state, want, have):
        if self.state != "rendered":
            known = dict((item["name"], item) for item in have)
            for item in want:
                self._own_speed(item, known.get(item["name"], {}))
        return super(Interfaces, self).build_commands(state, want, have)

    def _own_speed(self, item, have):
        """AOS does not show the speed when it is the one that the port has by itself."""
        speed = item.get("speed", "auto")
        if not speed.isdigit() or have.get("speed"):
            return
        if item.get("negotiate_auto") not in (None, have.get("negotiate_auto", True)):
            return
        answer = self._connection.get("show interfaces %s status" % item["name"]) or ""
        for line in answer.splitlines():
            words = line.split()
            # the configured speed, duplex, pause and FEC, then the trap and EEE
            if len(words) > 6 and words[0] == item["name"] and words[-6] == speed:
                item["speed"] = "auto"

    def set_commands(self, want, have):
        new = dict((name, want.get(name, default)) for name, _keyword, default in self.SETTINGS)
        old = dict(
            (name, (have or {}).get(name, default)) for name, _keyword, default in self.SETTINGS
        )
        commands = []

        def send(name):
            keyword = [item[1] for item in self.SETTINGS if item[0] == name][0]
            value = new[name]
            if name == "description":
                value = quote(value)
            elif isinstance(value, bool):
                value = "enable" if value else "disable"
            commands.append("interfaces port %s %s %s" % (want["name"], keyword, value))

        if new["description"] != old["description"]:
            send("description")
        self._negotiation(new, old, send)
        for name in ("mtu", "enabled"):
            if new[name] != old[name]:
                send(name)
        return commands

    @staticmethod
    def _negotiation(new, old, send):
        """The negotiation first: AOS changes the speed and the duplex mode with it.

        Enabling it clears both, disabling it clears the speed. They cannot be auto while it
        is disabled.
        """
        wanted = new["negotiate_auto"]
        lost = any(new[key] == "auto" and old[key] != "auto" for key in ("speed", "duplex"))
        if lost and not wanted and not old["negotiate_auto"]:
            new["negotiate_auto"] = True
            send("negotiate_auto")
            new["negotiate_auto"] = False
            old.update(negotiate_auto=True, speed="auto", duplex="auto")
        if wanted != old["negotiate_auto"]:
            if not wanted and new["duplex"] == "auto" and old["duplex"] != "auto":
                send("duplex")
                old["duplex"] = "auto"
            send("negotiate_auto")
            old["speed"] = "auto"
            if wanted:
                old["duplex"] = "auto"
        # AOS refuses a speed of 1000 in half duplex
        for name in ("speed", "duplex") if new["duplex"] == "half" else ("duplex", "speed"):
            if new[name] != old[name]:
                send(name)

    def delete_commands(self, have):
        return self.set_commands({"name": have["name"]}, have)
