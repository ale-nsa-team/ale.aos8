# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_import

from .aos8_module import TestAos8ResourceModule


class TestAos8IpImportModule(TestAos8ResourceModule):
    module = aos8_ip_import
    fixture = "aos8_ip_import.txt"

    ENTRIES = [
        dict(source_type="vrf", src_vrf_name="RED", all_routes=True),
        dict(source_type="evi", evi=50, all_routes=True),
        dict(source_type="isid", isid=1500, route_map="R1"),
        dict(dest_vrf_name="RED", source_type="vrf", src_vrf_default=True, all_routes=True),
        dict(dest_vrf_name="RED", source_type="evi", evi=5000, all_routes=True),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_default_vrf_by_name(self):
        entry = dict(
            dest_vrf_name="RED", source_type="vrf", src_vrf_name="default", all_routes=True
        )
        self.run_module(config=[entry], commands=[])

    def test_new_after_existing(self):
        self.run_module(
            changed=True,
            config=[self.ENTRIES[0], dict(source_type="evi", evi=51, all_routes=True)],
            commands=["ip import evi 51 all-routes"],
        )

    def test_change_of_filter(self):
        for state in ("merged", "replaced"):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True,
                state=state,
                config=[
                    dict(source_type="evi", evi=50, route_map="R1"),
                    dict(source_type="isid", isid=1500, all_routes=True),
                ],
                commands=[
                    "no ip import evi 50",
                    "ip import evi 50 route-map R1",
                    "no ip import isid 1500",
                    "ip import isid 1500 all-routes",
                ],
            )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(source_type="evi", evi=9)], commands=[])
        self.run_module(
            changed=True,
            state="deleted",
            config=[dict(dest_vrf_name="RED", source_type="evi", evi=5000)],
            commands=["vrf RED no ip import evi 5000"],
        )

    def test_refused_values(self):
        for bad in (
            dict(source_type="vrf", all_routes=True),
            dict(source_type="evi", evi=9),
            dict(source_type="evi", evi=9, all_routes=True, route_map="R1"),
        ):
            self.run_module(failed=True, config=[bad])
