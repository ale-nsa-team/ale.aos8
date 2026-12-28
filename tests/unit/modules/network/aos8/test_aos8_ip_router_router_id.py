# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_router_router_id

from .aos8_module import TestAos8ResourceModule


class TestAos8IpRouterRouterIdModule(TestAos8ResourceModule):
    module = aos8_ip_router_router_id
    fixture = "aos8_ip_router_router_id.txt"

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], {"router_id": "1.1.1.20"})

    def test_not_configured(self):
        self._data = "! IP Route Manager:\nvrf RED ip router router-id 2.2.2.10\n"
        self.assertEqual(self.run_module(state="gathered")["gathered"], {})

    def test_change(self):
        for state in ("merged", "replaced", "overridden"):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True,
                state=state,
                config=dict(router_id="1.1.1.21"),
                commands=["ip router router-id 1.1.1.21"],
            )

    def test_idempotent(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=dict(router_id="1.1.1.20"), commands=[])

    def test_not_valid(self):
        for value in ("0.0.0.0", "1.1.1", "1.1.1.256", "abc"):
            self.run_module(failed=True, config=dict(router_id=value))

    def primary(self, address):
        answer = "Router ID    = 1.1.1.20,\nPrimary addr = %s\n" % address
        data = self._data
        self.connection.get.side_effect = lambda command, *args, **kwargs: (
            answer if command == "show ip router-id" else data
        )

    def test_deleted(self):
        self.primary("10.10.10.1")
        self.run_module(
            changed=True,
            state="deleted",
            commands=["ip router router-id 10.10.10.1"],
        )

    def test_deleted_already(self):
        for address in ("1.1.1.20", "127.0.0.1"):
            self.primary(address)
            self.run_module(state="deleted", commands=[])
