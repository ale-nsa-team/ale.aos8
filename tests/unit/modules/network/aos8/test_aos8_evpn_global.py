# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_evpn_global

from .aos8_module import TestAos8ResourceModule


class TestAos8EvpnGlobalModule(TestAos8ResourceModule):
    module = aos8_evpn_global
    fixture = "aos8_evpn_global.txt"

    CONFIG = dict(node_type="spine", site_id="1.1", pod_id=1)

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.CONFIG)

    def test_idempotent(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.CONFIG, commands=[])
        self.run_module(config=dict(node_type="spine"), commands=[])

    def test_deleted(self):
        commands = ["no service bgp-evpn site-id", "service bgp-evpn node-type leaf"]
        self.run_module(changed=True, state="deleted", commands=commands)
        self._data = ""
        self.connection.edit_config.reset_mock()
        self.run_module(state="deleted", commands=[])
        self.assertEqual(self.run_module(state="gathered")["gathered"], {"node_type": "leaf"})
