# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ospf_interfaces

from .aos8_module import TestAos8ResourceModule


class TestAos8OspfInterfacesModule(TestAos8ResourceModule):
    module = aos8_ospf_interfaces
    fixture = "aos8_ospf_interfaces.txt"

    ENTRIES = [
        dict(
            name="t20",
            area_id="0.0.0.0",
            network="point-to-multipoint",
            hello_interval=5,
            bfd=True,
            admin_state="enable",
        ),
        dict(name="to spine", admin_state="disable"),
        dict(name="r20", vrf="RED", area_id="0.0.0.0", cost=4, admin_state="disable"),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_default_values_are_no_change(self):
        entries = [
            dict(name="t20", area_id="0", dead_interval=40),
            dict(
                name="to spine",
                vrf="default",
                cost=1,
                hello_interval=10,
                dead_interval=40,
                bfd=False,
            ),
        ]
        self.run_module(config=entries, commands=[])

    def test_hello_interval_of_an_enabled_interface(self):
        line = 'ip ospf interface "t20" '
        self.run_module(
            changed=True,
            config=[dict(name="t20", hello_interval=6, cost=3)],
            commands=[
                line + "admin-state disable",
                line + "cost 3",
                line + "hello-interval 6",
                line + "admin-state enable",
            ],
        )

    def test_replaced_keeps_the_area(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=[dict(name="r20", vrf="RED", cost=5)],
            commands=['vrf RED ip ospf interface "r20" cost 5'],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(name="r20")], commands=[])
        commands = ['vrf RED no ip ospf interface "r20"']
        self.run_module(
            changed=True, state="deleted", config=[dict(name="r20", vrf="RED")], commands=commands
        )
