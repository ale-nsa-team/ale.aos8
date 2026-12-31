# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_service_vpls

from .aos8_module import TestAos8ResourceModule


class TestAos8ServiceVplsModule(TestAos8ResourceModule):
    module = aos8_service_vpls
    fixture = "aos8_service_vpls.txt"

    ENTRIES = [
        dict(service_id=170, vpls_id=170, signaling="ldp", admin_state="enable"),
        dict(
            service_id=171,
            vpls_id=171,
            signaling="bgp",
            ve_id=5,
            description="vpls b",
            stats="enable",
            admin_state="disable",
        ),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_overridden_leaves_other_types(self):
        commands = ["no service 171"]
        self.run_module(
            changed=True, state="overridden", config=self.ENTRIES[:1], commands=commands
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(service_id=130)], commands=[])
        self.run_module(
            changed=True, state="deleted", commands=["no service 171", "no service 170"], sort=True
        )

    def test_refused_values(self):
        for bad in (
            dict(service_id=130, vpls_id=1, signaling="ldp"),
            dict(service_id=9, signaling="ldp"),
            dict(service_id=9, vpls_id=9, signaling="bgp"),
            dict(service_id=170, vpls_id=9),
            dict(service_id=170, service_mtu=9000),
        ):
            self.run_module(failed=True, config=[bad])
