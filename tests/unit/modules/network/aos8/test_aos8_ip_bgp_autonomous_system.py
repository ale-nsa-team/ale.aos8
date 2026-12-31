# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_bgp_autonomous_system

from .aos8_module import TestAos8ResourceModule


class TestAos8IpBgpAutonomousSystemModule(TestAos8ResourceModule):
    module = aos8_ip_bgp_autonomous_system
    fixture = "aos8_ip_bgp_autonomous_system.txt"

    def test_gathered(self):
        self.assertEqual(
            self.run_module(state="gathered")["gathered"], [{"autonomous_system": "65001"}]
        )
        self._data = "ip load bgp\nvrf RED ip bgp autonomous-system 65001\n"
        self.assertEqual(
            self.run_module(state="gathered")["gathered"], [{"autonomous_system": "1"}]
        )

    def test_idempotent(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=[{"autonomous_system": "65001"}], commands=[])

    def test_change(self):
        for state in ("merged", "replaced", "overridden"):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True,
                state=state,
                config=[{"autonomous_system": "65002"}],
                commands=["ip bgp autonomous-system 65002"],
            )

    def test_set_on_an_empty_switch(self):
        self._data = ""
        self.run_module(
            changed=True,
            config=[{"autonomous_system": "65001"}],
            commands=["ip bgp autonomous-system 65001"],
        )

    def test_deleted(self):
        self.run_module(changed=True, state="deleted", commands=["ip bgp autonomous-system 1"])
        self._data = "ip load bgp\n"
        self.connection.edit_config.reset_mock()
        self.run_module(state="deleted", commands=[])

    def test_dotted_number(self):
        self._data = "ip bgp autonomous-system 65546\n"
        self.run_module(config=[{"autonomous_system": "1.10"}], commands=[])

    def test_two_values(self):
        self.run_module(
            failed=True, config=[{"autonomous_system": "65001"}, {"autonomous_system": "65002"}]
        )
