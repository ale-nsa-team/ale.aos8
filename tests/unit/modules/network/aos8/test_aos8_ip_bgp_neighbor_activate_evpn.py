# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_bgp_neighbor_activate_evpn

from .aos8_module import TestAos8ResourceModule


class TestAos8IpBgpNeighborActivateEvpnModule(TestAos8ResourceModule):
    module = aos8_ip_bgp_neighbor_activate_evpn
    fixture = "aos8_ip_bgp_neighbor_activate_evpn.txt"

    ENTRIES = [{"ip_address": "1.1.1.20", "activate_evpn": True}]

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
                config=[self.ENTRIES[0], {"ip_address": "1.1.1.30", "activate_evpn": True}],
                commands=["ip bgp neighbor 1.1.1.30 activate-evpn"],
            )

    def test_missing_neighbor(self):
        result = self.run_module(
            failed=True, config=[{"ip_address": "9.9.9.9", "activate_evpn": True}]
        )
        self.assertIn("9.9.9.9 does not exist", result["msg"])
        self.connection.edit_config.assert_not_called()

    def test_deleted(self):
        self.run_module(
            changed=True,
            state="deleted",
            config=[{"ip_address": "1.1.1.20"}],
            commands=["no ip bgp neighbor 1.1.1.20 activate-evpn"],
        )
        self.connection.edit_config.reset_mock()
        self.run_module(state="deleted", config=[dict(ip_address="9.9.9.9")], commands=[])

    def test_turned_off(self):
        self.run_module(config=[{"ip_address": "1.1.1.30", "activate_evpn": False}], commands=[])
        self.run_module(
            changed=True,
            config=[{"ip_address": "1.1.1.20", "activate_evpn": False}],
            commands=["no ip bgp neighbor 1.1.1.20 activate-evpn"],
        )
