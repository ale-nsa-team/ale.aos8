# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_ospf_spf_timer

from .aos8_module import TestAos8ResourceModule


class TestAos8IpOspfSpfTimerModule(TestAos8ResourceModule):
    module = aos8_ip_ospf_spf_timer
    fixture = "aos8_ip_ospf_spf_timer.txt"

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], {"delay": 3, "hold": 4})
        result = self.run_module(state="gathered", config=dict(vrf_name="RED"))
        self.assertEqual(result["gathered"], {"delay": 5, "hold": 7, "vrf_name": "RED"})

    def test_idempotent(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=dict(delay=3, hold=4), commands=[])
            self.run_module(state=state, config=dict(vrf_name="RED", hold=7), commands=[])
        self.run_module(config=dict(hold=4), commands=[])

    def test_merged(self):
        self.run_module(
            changed=True,
            config=dict(delay=0, hold=4),
            commands=["ip ospf spf-timer delay 0"],
        )

    def test_replaced(self):
        for state in ("replaced", "overridden"):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True,
                state=state,
                config=dict(hold=9),
                commands=["ip ospf spf-timer delay 5", "ip ospf spf-timer hold 9"],
            )

    def test_deleted(self):
        self.run_module(
            changed=True,
            state="deleted",
            commands=["ip ospf spf-timer delay 5", "ip ospf spf-timer hold 10"],
        )
        self.connection.edit_config.reset_mock()
        self.run_module(state="deleted", config=dict(vrf_name="BLUE"), commands=[])

    def test_no_timer(self):
        self.run_module(failed=True, config=dict(vrf_name="RED"))
