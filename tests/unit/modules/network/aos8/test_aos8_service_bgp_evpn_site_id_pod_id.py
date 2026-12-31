# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_service_bgp_evpn_site_id_pod_id

from .aos8_module import TestAos8ResourceModule


class TestAos8ServiceBgpEvpnSiteIdPodIdModule(TestAos8ResourceModule):
    module = aos8_service_bgp_evpn_site_id_pod_id
    fixture = "aos8_service_bgp_evpn_site_id_pod_id.txt"

    def test_gathered(self):
        self.assertEqual(
            self.run_module(state="gathered")["gathered"], {"site_id": "1.1", "pod_id": 1}
        )

    def test_idempotent(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=dict(site_id="1.1", pod_id=1), commands=[])

    def test_change(self):
        for state in ("merged", "replaced", "overridden"):
            self.connection.edit_config.reset_mock()
            commands = ["no service bgp-evpn site-id", "service bgp-evpn site-id 2.1 pod-id 1"]
            self.run_module(
                changed=True, state=state, config=dict(site_id="2.1", pod_id=1), commands=commands
            )

    def test_deleted(self):
        self.run_module(changed=True, state="deleted", commands=["no service bgp-evpn site-id"])
        self._data = "! SVCMGR:\n"
        self.connection.edit_config.reset_mock()
        self.run_module(state="deleted", commands=[])
        self.assertEqual(self.run_module(state="gathered")["gathered"], {})
        self.run_module(failed=True, config=dict(pod_id=1))
