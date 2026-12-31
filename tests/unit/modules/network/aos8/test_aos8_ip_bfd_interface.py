# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_bfd_interface

from .aos8_module import TestAos8ResourceModule


class TestAos8IpBfdInterfaceModule(TestAos8ResourceModule):
    module = aos8_ip_bfd_interface
    fixture = "aos8_ip_bfd_interface.txt"

    ENTRIES = [
        dict(if_name="t20", ip_version="ip"),
        dict(if_name="to spine", ip_version="ip"),
        dict(if_name="v6t", ip_version="ipv6"),
        dict(if_name="r20", ip_version="ip", vrf_name="RED"),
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
                dict(if_name="t20", ip_version="ip"),
                dict(if_name="t20", ip_version="ipv6"),
                dict(if_name="r21", vrf_name="RED"),
            ],
            commands=['ipv6 bfd interface "t20"', 'vrf RED ip bfd interface "r21"'],
        )

    def test_overridden(self):
        self.run_module(
            changed=True,
            state="overridden",
            config=[dict(if_name="to spine"), dict(if_name="r20", vrf_name="RED")],
            commands=['no ip bfd interface "t20"', 'no ipv6 bfd interface "v6t"'],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(if_name="r20")], commands=[])
        self.run_module(
            changed=True,
            state="deleted",
            config=[dict(if_name="r20", vrf_name="RED")],
            commands=['vrf RED no ip bfd interface "r20"'],
        )

    def test_deleted_all(self):
        self.assertEqual(len(self.run_module(changed=True, state="deleted")["commands"]), 4)
