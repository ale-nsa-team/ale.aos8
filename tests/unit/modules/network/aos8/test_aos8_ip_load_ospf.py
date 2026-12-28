# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_load_ospf

from .aos8_module import TestAos8ResourceModule


class TestAos8IpLoadOspfModule(TestAos8ResourceModule):
    module = aos8_ip_load_ospf
    fixture = "aos8_ip_load_ospf.txt"

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], {"enabled": True})
        result = self.run_module(state="gathered", config=dict(vrf_name="RED"))
        self.assertEqual(result["gathered"], {"enabled": True, "vrf_name": "RED"})
        result = self.run_module(state="gathered", config=dict(vrf_name="BLUE"))
        self.assertEqual(result["gathered"], {"enabled": False, "vrf_name": "BLUE"})

    def test_idempotent(self):
        for state in ("merged", "replaced", "overridden"):
            for config in (
                dict(enabled=True),
                dict(vrf_name="RED"),
                dict(vrf_name="default"),
                dict(default=True),
            ):
                self.run_module(state=state, config=config, commands=[])

    def test_load(self):
        self.run_module(
            changed=True, config=dict(vrf_name="BLUE"), commands=["vrf BLUE ip load ospf"]
        )

    def test_load_in_the_default_vrf(self):
        self._data = "! VRF:\nvrf RED ip load ospf\n"
        self.run_module(changed=True, config=dict(enabled=True), commands=["ip load ospf"])

    def test_empty_snapshot(self):
        self._data = ""
        self.run_module(changed=True, config=dict(enabled=True), commands=["ip load ospf"])

    def test_unload_is_refused(self):
        result = self.run_module(failed=True, config=dict(enabled=False))
        self.assertIn("cannot unload", result["msg"])
        self.run_module(config=dict(vrf_name="BLUE", enabled=False), commands=[])
