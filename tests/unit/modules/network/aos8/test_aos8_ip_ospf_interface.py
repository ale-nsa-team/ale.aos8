# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_ospf_interface

from .aos8_module import TestAos8ResourceModule


class TestAos8IpOspfInterfaceModule(TestAos8ResourceModule):
    module = aos8_ip_ospf_interface
    fixture = "aos8_ip_ospf_interface.txt"

    ENTRIES = [
        dict(interface_name="t20"),
        dict(interface_name="to spine"),
        dict(interface_name="r20", vrf_name="RED"),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_merged(self):
        self.run_module(
            changed=True,
            config=[
                dict(interface_name="t20"),
                dict(interface_name="r20"),
                dict(interface_name="r21", vrf_name="RED"),
            ],
            commands=['ip ospf interface "r20"', 'vrf RED ip ospf interface "r21"'],
        )

    def test_overridden(self):
        self.run_module(
            changed=True,
            state="overridden",
            config=[dict(interface_name="t20", vrf_name="default")],
            commands=['no ip ospf interface "to spine"', 'vrf RED no ip ospf interface "r20"'],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(interface_name="r20")], commands=[])
        self.run_module(
            changed=True,
            state="deleted",
            config=[dict(interface_name="r20", vrf_name="RED")],
            commands=['vrf RED no ip ospf interface "r20"'],
        )

    def test_deleted_all(self):
        self.assertEqual(len(self.run_module(changed=True, state="deleted")["commands"]), 3)
