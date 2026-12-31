# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_bfd_interface_admin_state

from .aos8_module import TestAos8ResourceModule


class TestAos8IpBfdInterfaceAdminStateModule(TestAos8ResourceModule):
    module = aos8_ip_bfd_interface_admin_state
    fixture = "aos8_ip_bfd_interface_admin_state.txt"

    ENTRIES = [
        dict(if_name="t20", ip_version="ip", admin_state="enable"),
        dict(if_name="to spine", ip_version="ip", admin_state="disable"),
        dict(if_name="v6t", ip_version="ipv6", admin_state="enable"),
        dict(if_name="r20", ip_version="ip", admin_state="disable", vrf_name="RED"),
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
                dict(if_name="t20", admin_state="enable"),
                dict(if_name="to spine", admin_state="enable"),
                dict(if_name="v6t", ip_version="ipv6", admin_state="disable"),
                dict(if_name="r20", vrf_name="RED", admin_state="enable"),
            ],
            commands=[
                'ip bfd interface "to spine" admin-state enable',
                'ipv6 bfd interface "v6t" admin-state disable',
                'vrf RED ip bfd interface "r20" admin-state enable',
            ],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(if_name="r20", vrf_name="RED")], commands=[])
        self.run_module(
            changed=True,
            state="deleted",
            commands=[
                'ip bfd interface "t20" admin-state disable',
                'ipv6 bfd interface "v6t" admin-state disable',
            ],
        )

    def test_overridden(self):
        self.run_module(
            changed=True,
            state="overridden",
            config=[dict(if_name="v6t", ip_version="ipv6", admin_state="enable")],
            commands=['ip bfd interface "t20" admin-state disable'],
        )
