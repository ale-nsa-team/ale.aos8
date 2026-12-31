# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_bgp_neighbor_bfd_state

from .aos8_module import TestAos8ResourceModule


class TestAos8IpBgpNeighborBfdStateModule(TestAos8ResourceModule):
    module = aos8_ip_bgp_neighbor_bfd_state
    fixture = "aos8_ip_bgp_neighbor_bfd_state.txt"

    ENTRIES = [
        {"ip_address": "1.1.1.20", "bfd_state": "enable"},
        {"ip_address": "1.1.1.30", "bfd_state": "disable"},
        {"ip_address": "1.1.1.40", "bfd_state": "disable"},
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_new_after_existing(self):
        for state in ("merged", "replaced"):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True,
                state=state,
                config=[self.ENTRIES[0], {"ip_address": "1.1.1.30", "bfd_state": "enable"}],
                commands=["ip bgp neighbor 1.1.1.30 bfd-state enable"],
            )

    def test_missing_neighbor(self):
        result = self.run_module(
            failed=True, config=[{"ip_address": "9.9.9.9", "bfd_state": "enable"}]
        )
        self.assertIn("9.9.9.9 does not exist", result["msg"])
        self.connection.edit_config.assert_not_called()

    def test_deleted(self):
        self.run_module(
            changed=True,
            state="deleted",
            config=[{"ip_address": "1.1.1.20"}],
            commands=["ip bgp neighbor 1.1.1.20 bfd-state disable"],
        )
        self.connection.edit_config.reset_mock()
        self.run_module(state="deleted", config=[dict(ip_address="9.9.9.9")], commands=[])
