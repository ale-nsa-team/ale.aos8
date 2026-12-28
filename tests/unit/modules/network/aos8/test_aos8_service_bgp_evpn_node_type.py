# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_service_bgp_evpn_node_type

from .aos8_module import TestAos8ResourceModule


class TestAos8ServiceBgpEvpnNodeTypeModule(TestAos8ResourceModule):
    module = aos8_service_bgp_evpn_node_type
    fixture = "aos8_service_bgp_evpn_node_type.txt"

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], {"node_type": "spine"})

    def test_idempotent(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=dict(node_type="spine"), commands=[])

    def test_change(self):
        for state in ("merged", "replaced", "overridden", "deleted"):
            self.connection.edit_config.reset_mock()
            commands = ["service bgp-evpn node-type leaf"]
            self.run_module(
                changed=True, state=state, config=dict(node_type="leaf"), commands=commands
            )

    def test_default_value_is_not_shown(self):
        self._data = "! SVCMGR:\n"
        self.assertEqual(self.run_module(state="gathered")["gathered"], {"node_type": "leaf"})
        self.run_module(config=dict(node_type="leaf"), commands=[])
        self.run_module(state="deleted", commands=[])

    def test_value_is_needed(self):
        self.run_module(state="gathered")
        self.run_module(failed=True, config=dict(node_type=None))
