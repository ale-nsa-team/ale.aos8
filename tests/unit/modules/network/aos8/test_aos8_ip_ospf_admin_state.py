# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_ospf_admin_state

from .aos8_module import TestAos8ResourceModule


class TestAos8IpOspfAdminStateModule(TestAos8ResourceModule):
    module = aos8_ip_ospf_admin_state
    fixture = "aos8_ip_ospf_admin_state.txt"

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], {"admin_state": "enable"})
        for name, state in (("RED", "enable"), ("BLUE", "disable")):
            result = self.run_module(state="gathered", config=dict(vrf_name=name))
            self.assertEqual(result["gathered"], {"admin_state": state, "vrf_name": name})

    def test_idempotent(self):
        for state in ("merged", "replaced", "overridden"):
            for config in ({}, dict(default=True), dict(vrf_name="default"), dict(vrf_name="RED")):
                self.run_module(state=state, config=dict(config, admin_state="enable"), commands=[])
            self.run_module(
                state=state, config=dict(vrf_name="BLUE", admin_state="disable"), commands=[]
            )

    def test_change(self):
        for state in ("merged", "replaced", "overridden"):
            for config, prefix in (
                ({}, ""),
                (dict(default=True), ""),
                (dict(vrf_name="RED"), "vrf RED "),
            ):
                self.connection.edit_config.reset_mock()
                self.run_module(
                    changed=True,
                    state=state,
                    config=dict(config, admin_state="disable"),
                    commands=[prefix + "ip ospf admin-state disable"],
                )

    def test_deleted(self):
        self.run_module(changed=True, state="deleted", commands=["ip ospf admin-state disable"])
        self.connection.edit_config.reset_mock()
        config = dict(vrf_name="RED")
        self.run_module(
            changed=True,
            state="deleted",
            config=config,
            commands=["vrf RED ip ospf admin-state disable"],
        )
        self.connection.edit_config.reset_mock()
        self.run_module(state="deleted", config=dict(vrf_name="BLUE"), commands=[])

    def test_empty_snapshot(self):
        self._data = ""
        self.run_module(
            changed=True, config=dict(admin_state="enable"), commands=["ip ospf admin-state enable"]
        )
