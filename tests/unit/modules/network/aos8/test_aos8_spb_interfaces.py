# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_spb_interfaces

from .aos8_module import TestAos8ResourceModule


class TestAos8SpbInterfacesModule(TestAos8ResourceModule):
    module = aos8_spb_interfaces
    fixture = "aos8_spb_interfaces.txt"

    ENTRIES = [
        dict(
            port="1/1/6",
            metric=100,
            hello_interval=5,
            hello_multiplier=4,
            priority=70,
            admin_state="disable",
        ),
        dict(port="1/1/7", priority=0, type="multi-access"),
        dict(port="1/1/8", type="p2p"),
        dict(port="1/1/1"),
        dict(port="1/1/2"),
        dict(port="1/1/3"),
        dict(agg_id=30, metric=50),
        dict(agg_id=31),
        dict(agg_id=32),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])
        self.run_module(
            state="replaced", config=[dict(port="1/1/1-3"), dict(port="1/1/8")], commands=[]
        )

    def test_entry_in_the_middle_of_a_line(self):
        line = "spb isis interface port 1/1/6 metric 100 type multi-acce\x01spb isis interface port 1/1/7-8 metric 20"
        parsed = self.run_module(state="parsed", running_config=line)["parsed"]
        expected = [
            dict(port="1/1/6", metric=100, type="multi-access"),
            dict(port="1/1/7", metric=20),
            dict(port="1/1/8", metric=20),
        ]
        self.assertEqual(parsed, expected)

    def test_overridden_adds_before_it_removes(self):
        commands = [
            "spb isis interface port 1/1/9",
            "no spb isis interface linkagg 32",
            "no spb isis interface linkagg 31",
        ]
        config = self.ENTRIES[:-2] + [dict(port="1/1/9")]
        result = self.run_module_check(state="overridden", config=config)
        self.assertEqual(result["commands"][0], commands[0])
        self.assertEqual(sorted(result["commands"]), sorted(commands))

    def test_length_with_the_type_multi_access(self):
        entry = dict(port="1/1/9", type="multi-access", metric=16777214, hello_multiplier=4)
        # 99 characters, then 102
        self.run_module_check(config=[dict(entry, hello_interval=5)])
        bad = dict(entry, hello_interval=500, hello_multiplier=40)
        result = self.run_module(failed=True, config=[bad])
        self.assertIn("too many settings", result["msg"])
        # AOS keeps the type p2p of 1/1/8 in its configuration
        bad = dict(bad, port="1/1/8", type="p2p", priority=70)
        self.assertIn("too many settings", self.run_module(failed=True, config=[bad])["msg"])
        bad = dict(bad, port="1/1/9")
        # the same settings are possible on a point-to-point link
        self.run_module_check(config=[dict(bad, type="p2p", priority=70, admin_state="disable")])

    def test_port_that_the_switch_does_not_have(self):
        result = self.run_module(failed=True, config=[dict(port="1/1/99"), dict(port="1/1/1")])
        self.assertEqual(result["msg"], "The switch does not have port 1/1/99")

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(port="1/1/9")], commands=[])
        commands = ["no spb isis interface port 1/1/2", "no spb isis interface linkagg 30"]
        config = [dict(port="1/1/2"), dict(agg_id=30)]
        self.run_module(changed=True, state="deleted", config=config, commands=commands, sort=True)

    def test_refused_values(self):
        for bad in (
            dict(metric=5),
            dict(port="1/1/1", agg_id=1),
            dict(port="1/1/1", metric=16777215),
            dict(port="1/1/1", hello_interval=0),
            dict(port="1/1/1", hello_multiplier=1),
            dict(port="1/1/1", priority=128),
        ):
            self.run_module(failed=True, config=[bad])
