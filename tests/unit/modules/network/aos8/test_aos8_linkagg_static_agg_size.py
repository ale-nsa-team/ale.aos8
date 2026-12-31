# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_linkagg_static_agg_size

from .aos8_module import TestAos8ResourceModule


class TestAos8LinkaggStaticAggSizeModule(TestAos8ResourceModule):
    module = aos8_linkagg_static_agg_size
    fixture = "aos8_linkagg_static_agg_size.txt"

    ENTRIES = [
        dict(agg_id=10, size=4, admin_state="enable", name="LAG A"),
        dict(agg_id=12, size=4, admin_state="disable", hash="destination-mac"),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])
        config = [dict(self.ENTRIES[0], hash="source-and-destination-ip")]
        self.run_module(state="replaced", config=config, commands=[])

    def test_merged(self):
        self.run_module(
            changed=True,
            config=[
                dict(agg_id=10, admin_state="disable"),
                dict(agg_id=13, agg_id_range_end=14, size=2),
            ],
            commands=[
                "linkagg static agg 10 admin-state disable",
                "linkagg static agg 13 size 2",
                "linkagg static agg 14 size 2",
            ],
        )

    def test_a_new_size_creates_the_link_aggregate_again(self):
        self.run_module(
            changed=True,
            config=[dict(agg_id=10, size=8)],
            commands=[
                "no linkagg static agg 10",
                "linkagg static agg 10 size 8 admin-state enable",
                'linkagg static agg 10 name "LAG A"',
            ],
        )

    def test_replaced(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=[dict(agg_id=12, size=4), dict(agg_id=10, size=4)],
            commands=[
                "linkagg static agg 12 hash source-and-destination-ip",
                "linkagg static agg 12 admin-state enable",
                "no linkagg static agg 10 name",
            ],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(agg_id=2)], commands=[])
        self.run_module(
            changed=True,
            state="deleted",
            config=[dict(agg_id=10, agg_id_range_end=20)],
            commands=["no linkagg static agg 10", "no linkagg static agg 12"],
        )

    def test_refused_values(self):
        for bad in (
            dict(agg_id=20),
            dict(agg_id=20, agg_id_range_end=19, size=2),
            dict(agg_id=20, size=2, multi_chassis_active=True),
        ):
            self.run_module(failed=True, config=[bad])
