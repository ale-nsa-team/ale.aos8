# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_pim_interface config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8VrfBase,
    quote,
    vrf_prefix,
)


class IpPimInterface(Aos8VrfBase):
    """The aos8_ip_pim_interface config class"""

    RESOURCE = "ip_pim_interface"
    # the options in the order of the command, with their default values
    NUMBERS = (
        ("hello_interval", 30),
        ("triggered_hello", 5),
        ("joinprune_interval", 60),
        ("hello_holdtime", 105),
        ("joinprune_holdtime", 210),
        ("prune_delay", 500),
        ("override_interval", 2500),
        ("dr_priority", 1),
        ("prune_limit_interval", 60),
        ("graft_retry_interval", 3),
        ("df_election_robustness", 3),
        ("joinprune_mtu", 0),
        ("joinprune_delay", 0),
    )

    def item_key(self, item):
        return (item.get("vrf_name"), item["if_name"])

    def comparable(self, item):
        values = dict((name, item.get(name, default)) for name, default in self.NUMBERS)
        return dict(values, stub=bool(item.get("stub")))

    def _command(self, item, remove=""):
        return "%s%sip pim interface %s" % (vrf_prefix(item), remove, quote(item["if_name"]))

    def set_commands(self, want, have):
        command = self._command(want)
        new, old = self.comparable(want), self.comparable(have or {})
        for name, _default in self.NUMBERS:
            if new[name] != old[name]:
                command += " %s %s" % (name.replace("_", "-"), new[name])
        if new["stub"] != old["stub"]:
            command += " stub" if new["stub"] else " no stub"
        return [command]

    def delete_commands(self, have):
        return [self._command(have, "no ")]
