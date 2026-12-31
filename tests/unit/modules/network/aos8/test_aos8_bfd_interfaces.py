# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_bfd_interfaces

from .aos8_module import TestAos8ResourceModule


class TestAos8BfdInterfacesModule(TestAos8ResourceModule):
    module = aos8_bfd_interfaces
    fixture = "aos8_bfd_interfaces.txt"

    ENTRIES = [
        dict(name="t20", transmit=300, admin_state="enable"),
        dict(name="to spine", admin_state="disable"),
        dict(name="r20", vrf="RED", admin_state="disable"),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_timers_of_the_switch_are_the_default_ones(self):
        entry = dict(name="to spine", transmit=200, receive=300, multiplier=4)
        self.run_module(config=[entry], commands=[])

    def test_replaced(self):
        line = 'ip bfd interface "t20" '
        commands = [line + "admin-state disable", line + "transmit 200"]
        self.run_module(
            changed=True, state="replaced", config=[dict(name="t20")], commands=commands
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(name="r20")], commands=[])
        self.assertEqual(len(self.run_module(changed=True, state="deleted")["commands"]), 3)
