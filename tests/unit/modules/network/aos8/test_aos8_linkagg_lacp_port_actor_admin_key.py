# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_linkagg_lacp_port_actor_admin_key

from .aos8_module import TestAos8ResourceModule


class TestAos8LinkaggLacpPortActorAdminKeyModule(TestAos8ResourceModule):
    module = aos8_linkagg_lacp_port_actor_admin_key
    fixture = "aos8_linkagg_lacp_port_actor_admin_key.txt"

    ENTRIES = [
        dict(
            port="1/1/7",
            actor_admin_key=100,
            actor_system_priority=65,
            actor_system_id="00:20:da:06:ba:d3",
            partner_admin_key=7,
            partner_admin_port=7,
            partner_admin_state=["active", "aggregate"],
            actor_admin_state=["timeout", "aggregate"],
        ),
        dict(port="1/1/8", actor_admin_key=34),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_merged_keeps_what_is_not_given(self):
        self.run_module(config=[dict(port="1/1/7", actor_admin_key=100)], commands=[])
        self.run_module(config=[dict(port="1/1/8", actor_admin_state=["none"])], commands=[])

    def test_new_key_adds_the_port_again(self):
        self.run_module(
            changed=True,
            config=[dict(port="1/1/7", actor_admin_key=5)],
            commands=[
                "no linkagg lacp port 1/1/7",
                "linkagg lacp port 1/1/7 actor admin-key 5",
                "linkagg lacp port 1/1/7 actor system-id 00:20:da:06:ba:d3",
                "linkagg lacp port 1/1/7 actor system-priority 65",
                "linkagg lacp port 1/1/7 partner admin-key 7",
                "linkagg lacp port 1/1/7 partner admin-port 7",
                "no linkagg lacp port 1/1/7 actor admin-state active",
                "linkagg lacp port 1/1/7 partner admin-state active aggregate",
            ],
        )

    def test_range_with_an_existing_port(self):
        self.run_module(
            changed=True,
            config=[dict(port="1/1/8", port_range_end="1/1/9", actor_admin_key=34)],
            commands=["linkagg lacp port 1/1/9 actor admin-key 34"],
        )

    def test_replaced(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=[dict(port="1/1/7", actor_admin_key=100, partner_admin_key=7)],
            commands=[
                "no linkagg lacp port 1/1/7 actor system-id",
                "no linkagg lacp port 1/1/7 actor system-priority",
                "no linkagg lacp port 1/1/7 partner admin-port",
                "linkagg lacp port 1/1/7 actor admin-state active timeout aggregate",
                "linkagg lacp port 1/1/7 partner admin-state aggregate",
            ],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(port="1/1/5")], commands=[])
        commands = ["no linkagg lacp port 1/1/7", "no linkagg lacp port 1/1/8"]
        self.run_module(changed=True, state="deleted", commands=commands)

    def test_refused_values(self):
        for bad in (
            dict(port="1/1/9"),
            dict(port="1/1/25A", port_range_end="24A", actor_admin_key=1),
        ):
            self.run_module(failed=True, config=[bad])
