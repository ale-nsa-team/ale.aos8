# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_export

from .aos8_module import TestAos8ResourceModule


class TestAos8IpExportModule(TestAos8ResourceModule):
    module = aos8_ip_export
    fixture = "aos8_ip_export.txt"

    ENTRIES = [
        dict(vrf_name="RED", export_type="all_routes"),
        dict(vrf_name="BLUE", export_type="to_all_vrfs_route_map", route_map="R1"),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_change(self):
        for state in ("merged", "replaced"):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True,
                state=state,
                config=[
                    dict(vrf_name="BLUE", export_type="all_routes"),
                    dict(vrf_name="default", export_type="route_map", route_map="R2"),
                ],
                commands=[
                    "vrf BLUE no ip export",
                    "vrf BLUE ip export all-routes",
                    "ip export route-map R2",
                ],
            )

    def test_overridden(self):
        commands = ["vrf BLUE no ip export"]
        self.run_module(
            changed=True, state="overridden", config=self.ENTRIES[:1], commands=commands
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(vrf_name="default")], commands=[])
        commands = ["vrf RED no ip export"]
        self.run_module(
            changed=True, state="deleted", config=[dict(vrf_name="RED")], commands=commands
        )

    def test_refused_values(self):
        for bad in (dict(vrf_name="X"), dict(vrf_name="X", export_type="route_map")):
            self.run_module(failed=True, config=[bad])
