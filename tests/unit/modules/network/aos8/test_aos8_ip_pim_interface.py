# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_pim_interface

from .aos8_module import TestAos8ResourceModule


class TestAos8IpPimInterfaceModule(TestAos8ResourceModule):
    module = aos8_ip_pim_interface
    fixture = "aos8_ip_pim_interface.txt"

    ENTRIES = [
        dict(if_name="t20", hello_interval=60, triggered_hello=6, dr_priority=5, stub=True),
        dict(if_name="to spine"),
        dict(if_name="r20", vrf_name="RED", stub=True),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_default_values_are_no_change(self):
        entry = dict(if_name="to spine", hello_interval=30, dr_priority=1, stub=False)
        self.run_module(state="replaced", config=[entry], commands=[])

    def test_merged_sends_only_what_changes(self):
        self.run_module(
            changed=True,
            config=[dict(if_name="t20", dr_priority=6), dict(if_name="x", vrf_name="RED")],
            commands=['ip pim interface "t20" dr-priority 6', 'vrf RED ip pim interface "x"'],
        )

    def test_replaced(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=[dict(if_name="t20", dr_priority=5)],
            commands=['ip pim interface "t20" hello-interval 30 triggered-hello 5 no stub'],
        )

    def test_overridden(self):
        self.run_module(
            changed=True,
            state="overridden",
            config=[dict(if_name="to spine")],
            commands=['no ip pim interface "t20"', 'vrf RED no ip pim interface "r20"'],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(if_name="r20")], commands=[])
        self.assertEqual(len(self.run_module(changed=True, state="deleted")["commands"]), 3)
