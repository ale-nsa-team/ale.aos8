# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_lacp_interfaces

from .aos8_module import TestAos8ResourceModule


class TestAos8LacpInterfacesModule(TestAos8ResourceModule):
    module = aos8_lacp_interfaces
    fixture = "aos8_lacp_interfaces.txt"

    ENTRIES = [
        dict(
            name="1/1/7",
            mode="passive",
            rate="fast",
            system=dict(priority=65, address="00:20:da:06:ba:d3"),
            partner=dict(key=7, port=7),
        ),
        dict(name="1/1/8", mode="active", rate="fast"),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_other_forms_of_the_same_values(self):
        self.run_module(config=[dict(name="1/1/8", mode="active", rate="fast")], commands=[])
        entry = dict(name="1/1/7", system=dict(address="00-20-DA-06-BA-D3"))
        self.run_module(config=[entry], commands=[])

    def test_the_port_keeps_its_key(self):
        self.run_module(
            changed=True,
            config=[dict(name="1/1/8", partner=dict(key=3))],
            commands=[
                "no linkagg lacp port 1/1/8",
                "linkagg lacp port 1/1/8 actor admin-key 34",
                "linkagg lacp port 1/1/8 partner admin-key 3",
            ],
        )

    def test_rate(self):
        self.run_module(
            changed=True,
            config=[dict(name="1/1/8", rate="normal")],
            commands=["no linkagg lacp port 1/1/8 actor admin-state timeout"],
        )

    def test_deleted_keeps_the_port_in_lacp(self):
        self.run_module(state="deleted", config=[dict(name="1/1/8")], commands=[])
        commands = self.run_module(changed=True, state="deleted")["commands"]
        self.assertIn("linkagg lacp port 1/1/7 actor admin-key 100", commands)

    def test_port_without_lacp(self):
        self.run_module(failed=True, config=[dict(name="1/1/1", rate="fast")])
