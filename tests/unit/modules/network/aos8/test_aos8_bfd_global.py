# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_bfd_global

from .aos8_module import TestAos8ResourceModule


class TestAos8BfdGlobalModule(TestAos8ResourceModule):
    module = aos8_bfd_global
    fixture = "aos8_bfd_global.txt"

    CONFIG = dict(
        transmit=200,
        multiplier=4,
        admin_state="enable",
        vrfs=[dict(vrf="RED", admin_state="enable")],
    )

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.CONFIG)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.CONFIG, commands=[])

    def test_default_values_are_no_change(self):
        self.run_module(config=dict(receive=300, echo_interval=300), commands=[])
        self.run_module(config=dict(vrfs=[dict(vrf="BLUE", admin_state="disable")]), commands=[])

    def test_deleted_vrf_of_the_task(self):
        config = dict(vrfs=[dict(vrf="RED")])
        commands = ["vrf RED ip bfd admin-state disable"]
        self.run_module(changed=True, state="deleted", config=config, commands=commands)

    def test_deleted(self):
        self.run_module(
            changed=True,
            state="deleted",
            commands=[
                "ip bfd admin-state disable",
                "vrf RED ip bfd admin-state disable",
                "ip bfd multiplier 3",
                "ip bfd transmit 300",
            ],
        )
