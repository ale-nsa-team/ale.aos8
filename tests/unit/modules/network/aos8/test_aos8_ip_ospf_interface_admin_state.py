# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_ospf_interface_admin_state

from .aos8_module import TestAos8ResourceModule


class TestAos8IpOspfInterfaceAdminStateModule(TestAos8ResourceModule):
    module = aos8_ip_ospf_interface_admin_state
    fixture = "aos8_ip_ospf_interface_admin_state.txt"

    def entry(self, name, value, **kwargs):
        return dict(interface_name=name, admin_state=value, **kwargs)

    def expected(self):
        return [
            self.entry("val 31", "enable"),
            self.entry("val32", "disable"),
            self.entry("red33", "enable", vrf_name="RED"),
        ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.expected())

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.expected(), commands=[])

    def test_change(self):
        for state in ("merged", "replaced"):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True,
                state=state,
                config=[
                    self.entry("red33", "disable", vrf_name="RED"),
                    self.entry("val 31", "disable", default=True),
                ],
                commands=[
                    'vrf RED ip ospf interface "red33" admin-state disable',
                    'ip ospf interface "val 31" admin-state disable',
                ],
            )

    def test_new_interface_after_an_existing_one(self):
        self.run_module(
            changed=True,
            config=[self.entry("val 31", "enable"), self.entry("other", "enable")],
            commands=['ip ospf interface "other" admin-state enable'],
        )

    def test_overridden(self):
        self.run_module(
            changed=True,
            state="overridden",
            config=[self.entry("val32", "disable")],
            commands=[
                'ip ospf interface "val 31" admin-state disable',
                'vrf RED ip ospf interface "red33" admin-state disable',
            ],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(interface_name="val32")], commands=[])
        self.run_module(
            changed=True,
            state="deleted",
            commands=[
                'ip ospf interface "val 31" admin-state disable',
                'vrf RED ip ospf interface "red33" admin-state disable',
            ],
        )

    def test_empty_snapshot(self):
        self._data = ""
        self.assertEqual(self.run_module(state="gathered")["gathered"], [])
