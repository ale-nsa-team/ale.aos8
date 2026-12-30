# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 spb_global fact class
"""

import re

from ansible.module_utils.connection import ConnectionError

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.spb_global.spb_global import (
    SpbGlobalArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


class SpbGlobalFacts(Aos8FactsBase):
    """Reads the B-VLANs, the settings of ISIS-SPB and the overload state"""

    RESOURCE = "spb_global"
    ARGSPEC = SpbGlobalArgs
    COMMAND = "show configuration snapshot vlan spb-isis"
    # the only place where AOS shows the overload state
    STATE = "show spb isis info"
    WAITS = ("initial", "second", "max")

    def get_device_data(self, connection):
        data = super(SpbGlobalFacts, self).get_device_data(connection)
        try:
            return "%s\n%s" % (data, connection.get(self.STATE) or "")
        except ConnectionError:
            # a model without SPB does not have the command
            return data

    @staticmethod
    def numbers(text):
        """The numbers of a list of ranges: 4001-4002,4005"""
        for part in text.split(","):
            first, _dash, last = part.partition("-")
            yield from range(int(first), int(last or first) + 1)

    @staticmethod
    def number(text):
        """The number of an I-SID, also when it is dotted: 0.19.137 -> 5001"""
        number = 0
        for part in text.split("."):
            number = number * 256 + int(part)
        return number

    def parse(self, data):
        bvlans, config = {}, {"admin_state": "disable"}

        def bvlan(number):
            return bvlans.setdefault(int(number), {"bvlan_id": int(number)})

        for match in re.finditer(r"(?m)^\s*spb bvlan\s+([\d,-]+) admin-state (\w+)", data):
            for number in self.numbers(match.group(1)):
                bvlan(number)["admin_state"] = match.group(2)
        for match in re.finditer(r'(?m)^\s*spb bvlan\s+(\d+) name "([^"]*)"', data):
            bvlan(match.group(1))["name"] = match.group(2)
        for match in re.finditer(r"(?m)^\s*spb isis bvlan (\d+) ect-id (\d+)", data):
            bvlan(match.group(1))["ect_id"] = int(match.group(2))
        if bvlans:
            config["bvlans"] = [bvlans[number] for number in sorted(bvlans)]
        for match in re.finditer(r"(?m)^\s*(no )?spb isis (\S+)(.*?)\s*$", data):
            self.setting(config, bool(match.group(1)), match.group(2), match.group(3).split())
        state = re.search(r"LSDB Overload\s*=\s*(Disabled|Manual on boot|Manual)\s*([^,\n]*)", data)
        # an overload with a time limit ends by itself, so it is not a value of the option
        if state and (state.group(1) != "Manual" or "Indefinitely" in state.group(2)):
            config["overload"] = state.group(1) == "Manual"
        return config

    def setting(self, config, removed, keyword, values):
        """Adds the setting of one line of the configuration."""
        name, value = keyword.replace("-", "_"), values[-1] if values else None
        if keyword in ("control-bvlan", "bridge-priority"):
            config[name] = int(value)
        elif keyword in ("admin-state", "area-address", "source-id", "control-address"):
            config[name] = value.lower()
        elif keyword in ("spf-wait", "lsp-wait"):
            times = dict(zip(values[::2], values[1::2]))
            config.setdefault("timers", {})[keyword[:3]] = dict(
                (key + "_wait", int(times[key + "-wait"]))
                for key in self.WAITS
                if key + "-wait" in times
            )
        elif keyword == "graceful-restart":
            option = "helper" if values else "enabled"
            config.setdefault(name, {})[option] = False if removed or values else True
        elif keyword == "rapid-lsp-converge":
            entry = config.setdefault(name, {})
            if values[0] == "isid":
                entry["isid"] = self.number(value)
            else:
                entry["enabled"] = value == "enable"
        elif keyword == "load-balance":
            config[name] = True
        elif keyword == "overload-on-boot":
            config[name] = {"enabled": True}
            if value:
                config[name]["timeout"] = int(value)
