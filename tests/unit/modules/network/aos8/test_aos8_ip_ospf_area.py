# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_ospf_area

from .aos8_module import TestAos8ResourceModule


class TestAos8IpOspfAreaModule(TestAos8ResourceModule):
    module = aos8_ip_ospf_area
    fixture = "aos8_ip_ospf_area.txt"

    def entry(self, area, kind="normal", summary="enable", **kwargs):
        return dict(area_id=area, type=kind, summary=summary, **kwargs)

    def expected(self):
        return [
            self.entry("0.0.0.0"),
            self.entry("0.0.0.1"),
            self.entry("0.0.0.3", "stub", "disable"),
            self.entry("0.0.0.4", "nssa"),
            self.entry("0.0.0.0", vrf_name="RED"),
        ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.expected())

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.expected(), commands=[])

    def test_merged_keeps_what_is_not_given(self):
        config = [dict(area_id="3"), dict(area_id="4"), dict(area_id="0", vrf_name="RED")]
        self.run_module(config=config, commands=[])

    def test_merged(self):
        self.run_module(
            changed=True,
            config=[
                dict(area_id="7", type="stub", summary="disable", vrf_name="RED"),
                dict(area_id="0.0.0.3", type="normal"),
                dict(area_id="0.0.0.4", summary="disable"),
            ],
            commands=[
                "vrf RED ip ospf area 0.0.0.7",
                "vrf RED ip ospf area 0.0.0.7 type stub",
                "vrf RED ip ospf area 0.0.0.7 summary disable",
                "ip ospf area 0.0.0.3 type normal",
                "ip ospf area 0.0.0.4 summary disable",
            ],
        )

    def test_replaced(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=[dict(area_id="0.0.0.3", type="stub"), dict(area_id="0.0.0.4")],
            commands=["ip ospf area 0.0.0.3 summary enable", "ip ospf area 0.0.0.4 type normal"],
        )

    def test_the_backbone_is_created_first_and_removed_last(self):
        self._data = ""
        self.run_module(
            changed=True,
            config=[dict(area_id="1"), dict(area_id="0")],
            commands=["ip ospf area 0.0.0.0", "ip ospf area 0.0.0.1"],
        )

    def test_deleted_all(self):
        self.run_module(
            changed=True,
            state="deleted",
            commands=[
                "no ip ospf area 0.0.0.1",
                "no ip ospf area 0.0.0.3",
                "no ip ospf area 0.0.0.4",
                "no ip ospf area 0.0.0.0",
                "vrf RED no ip ospf area 0.0.0.0",
            ],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(area_id="0.0.0.8")], commands=[])
        self.run_module(
            changed=True,
            state="deleted",
            config=[dict(area_id="3")],
            commands=["no ip ospf area 0.0.0.3"],
        )

    def test_refused_values(self):
        self.run_module(failed=True, config=[dict(area_id="0.0.0.0", type="stub")])
        self.run_module(failed=True, config=[dict(area_id="0.0.0.1", summary="disable")])
