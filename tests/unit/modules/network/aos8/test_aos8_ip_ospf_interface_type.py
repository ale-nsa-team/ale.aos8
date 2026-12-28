# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_ospf_interface_type

from .aos8_module import TestAos8ResourceModule


class TestAos8IpOspfInterfaceTypeModule(TestAos8ResourceModule):
    module = aos8_ip_ospf_interface_type
    fixture = "aos8_ip_ospf_interface_type.txt"

    def entry(self, name, value, **kwargs):
        return dict(interface_name=name, interface_type=value, **kwargs)

    def expected(self):
        return [
            self.entry("val 31", "point-to-point"),
            self.entry("val32", "broadcast"),
            self.entry("red33", "non-broadcast", vrf_name="RED"),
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
                    self.entry("red33", "point-to-point", vrf_name="RED"),
                    self.entry("val 31", "non-broadcast", default=True),
                ],
                commands=[
                    'vrf RED ip ospf interface "red33" type point-to-point',
                    'ip ospf interface "val 31" type non-broadcast',
                ],
            )

    def test_new_interface_after_an_existing_one(self):
        self.run_module(
            changed=True,
            config=[self.entry("val 31", "point-to-point"), self.entry("other", "point-to-point")],
            commands=['ip ospf interface "other" type point-to-point'],
        )

    def test_overridden(self):
        self.run_module(
            changed=True,
            state="overridden",
            config=[self.entry("val32", "broadcast")],
            commands=[
                'ip ospf interface "val 31" type broadcast',
                'vrf RED ip ospf interface "red33" type broadcast',
            ],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(interface_name="val32")], commands=[])
        self.run_module(
            changed=True,
            state="deleted",
            commands=[
                'ip ospf interface "val 31" type broadcast',
                'vrf RED ip ospf interface "red33" type broadcast',
            ],
        )

    def test_empty_snapshot(self):
        self._data = ""
        self.assertEqual(self.run_module(state="gathered")["gathered"], [])
