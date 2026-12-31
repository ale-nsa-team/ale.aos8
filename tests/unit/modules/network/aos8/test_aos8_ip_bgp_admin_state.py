# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_bgp_admin_state

from .aos8_module import TestAos8ResourceModule


class TestAos8IpBgpAdminStateModule(TestAos8ResourceModule):
    module = aos8_ip_bgp_admin_state
    fixture = "aos8_ip_bgp_admin_state.txt"

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], {"admin_state": "enable"})
        self._data = "ip load bgp\nvrf RED ip bgp admin-state enable\n"
        self.assertEqual(self.run_module(state="gathered")["gathered"], {"admin_state": "disable"})

    def test_idempotent(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config={"admin_state": "enable"}, commands=[])

    def test_change(self):
        for state in ("merged", "replaced", "overridden"):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True,
                state=state,
                config={"admin_state": "disable"},
                commands=["ip bgp admin-state disable"],
            )

    def test_set_on_an_empty_switch(self):
        self._data = ""
        self.run_module(
            changed=True, config={"admin_state": "enable"}, commands=["ip bgp admin-state enable"]
        )

    def test_deleted(self):
        self.run_module(changed=True, state="deleted", commands=["ip bgp admin-state disable"])
        self._data = "ip load bgp\n"
        self.connection.edit_config.reset_mock()
        self.run_module(state="deleted", commands=[])
