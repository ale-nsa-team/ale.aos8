# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_bgp_cluster_id

from .aos8_module import TestAos8ResourceModule


class TestAos8IpBgpClusterIdModule(TestAos8ResourceModule):
    module = aos8_ip_bgp_cluster_id
    fixture = "aos8_ip_bgp_cluster_id.txt"

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], [{"ip_address": "1.1.1.1"}])
        self._data = "ip load bgp\nvrf RED ip bgp cluster-id 1.1.1.1\n"
        self.assertEqual(self.run_module(state="gathered")["gathered"], [{"ip_address": "0.0.0.0"}])

    def test_idempotent(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=[{"ip_address": "1.1.1.1"}], commands=[])

    def test_change(self):
        for state in ("merged", "replaced", "overridden"):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True,
                state=state,
                config=[{"ip_address": "2.2.2.2"}],
                commands=["ip bgp cluster-id 2.2.2.2"],
            )

    def test_set_on_an_empty_switch(self):
        self._data = ""
        self.run_module(
            changed=True, config=[{"ip_address": "1.1.1.1"}], commands=["ip bgp cluster-id 1.1.1.1"]
        )

    def test_deleted(self):
        self.run_module(changed=True, state="deleted", commands=["ip bgp cluster-id 0.0.0.0"])
        self._data = "ip load bgp\n"
        self.connection.edit_config.reset_mock()
        self.run_module(state="deleted", commands=[])

    def test_two_values(self):
        self.run_module(failed=True, config=[{"ip_address": "1.1.1.1"}, {"ip_address": "2.2.2.2"}])
