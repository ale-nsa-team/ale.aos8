# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_linkagg_static_port_agg

from .aos8_module import TestAos8ResourceModule


class TestAos8LinkaggStaticPortAggModule(TestAos8ResourceModule):
    module = aos8_linkagg_static_port_agg
    fixture = "aos8_linkagg_static_port_agg.txt"

    ENTRIES = [dict(port="1/1/5", agg_id=10), dict(port="1/1/6", agg_id=12)]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_merged(self):
        self.run_module(
            changed=True,
            config=[dict(port="1/1/5", port_range_end=7, agg_id=10)],
            commands=[
                "no linkagg static port 1/1/6",
                "linkagg static port 1/1/6 agg 10",
                "linkagg static port 1/1/7 agg 10",
            ],
        )

    def test_overridden(self):
        self.run_module(
            changed=True,
            state="overridden",
            config=[dict(port="1/1/6", agg_id=12)],
            commands=["no linkagg static port 1/1/5"],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(port="1/1/8")], commands=[])
        self.run_module(
            changed=True,
            state="deleted",
            config=[dict(port="1/1/5", port_range_end=8)],
            commands=["no linkagg static port 1/1/5", "no linkagg static port 1/1/6"],
        )

    def test_refused_values(self):
        for bad in (
            dict(port="1/1/9"),
            dict(port="five", agg_id=10),
            dict(port="1/1/5", port_range_end=4, agg_id=10),
        ):
            self.run_module(failed=True, config=[bad])
