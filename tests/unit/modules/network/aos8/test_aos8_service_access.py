# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_service_access

from .aos8_module import TestAos8ResourceModule


class TestAos8ServiceAccessModule(TestAos8ResourceModule):
    module = aos8_service_access
    fixture = "aos8_service_access.txt"

    SEGMENT = dict(vlan_xlation="enable", evpn_ethernet_segment="enable")
    ENTRIES = [
        dict(port="1/1/21", vlan_xlation="enable", description="to server"),
        dict(port="1/1/22"),
        dict(port="1/1/23", hybrid="enable"),
        dict(SEGMENT, agg_id=10, multi_homing="all-active", description="to: hybrid enable"),
        dict(SEGMENT, agg_id=11),
        dict(SEGMENT, agg_id=12, esi="00:00:04:05:06"),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_default_values_are_no_change(self):
        entry = dict(self.SEGMENT, agg_id=11, multi_homing="single-active", es_description=None)
        self.run_module(config=[entry], commands=[])
        # the mode of a port that is not an Ethernet segment does not count
        self.run_module(config=[dict(port="1/1/22", multi_homing="all-active")], commands=[])

    def test_one_description(self):
        self.run_module(
            changed=True,
            config=[dict(port="1/1/22", es_description="b")],
            commands=['service access port 1/1/22 description "b"'],
        )

    def test_replaced(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=[dict(agg_id=10)],
            commands=[
                "service access linkagg 10 evpn-ethernet-segment disable",
                "service access linkagg 10 no description",
            ],
        )

    def test_ranges(self):
        self.run_module(
            changed=True,
            config=[dict(port="1/1/22-25"), dict(agg_id=12, agg_id_range_end=13)],
            commands=[
                "service access port 1/1/24",
                "service access port 1/1/25",
                "service access linkagg 13",
            ],
        )
        self.connection.edit_config.reset_mock()
        commands = ["no service access linkagg 11", "no service access linkagg 10"]
        config = [dict(agg_id=10, agg_id_range_end=11)]
        self.run_module(changed=True, state="deleted", config=config, commands=commands, sort=True)

    def test_refused_values(self):
        for bad in (
            dict(hybrid="enable"),
            dict(port="1/1/1", agg_id=1),
            dict(agg_id=10, multi_homing="single-active"),
            dict(agg_id=11, multi_homing="all-active"),
            dict(agg_id=9, description="a", es_description="b"),
        ):
            self.run_module(failed=True, config=[bad])
