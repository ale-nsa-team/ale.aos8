# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_linkagg_lacp_agg_size

from .aos8_module import TestAos8ResourceModule


class TestAos8LinkaggLacpAggSizeModule(TestAos8ResourceModule):
    module = aos8_linkagg_lacp_agg_size
    fixture = "aos8_linkagg_lacp_agg_size.txt"

    ENTRIES = [
        dict(
            agg_id=2,
            size=2,
            name="Up link",
            admin_state="disable",
            actor_admin_key=101,
            actor_system_priority=100,
            actor_system_id="00:20:da:81:d5:b0",
            partner_system_id="00:20:da:4c:81:20",
            partner_system_priority=55,
            partner_admin_key=3,
            hash="source-ip",
        ),
        dict(agg_id=3, size=2, admin_state="enable", actor_admin_key=34),
        dict(agg_id=4, size=2, admin_state="enable"),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_merged_keeps_what_is_not_given(self):
        self.run_module(config=[dict(agg_id=2, size=2), dict(agg_id=3)], commands=[])
        config = [dict(agg_id=2, actor_system_id="0-20-DA-81-D5-B0")]
        self.run_module(config=config, commands=[])

    def test_merged(self):
        self.run_module(
            changed=True,
            config=[dict(agg_id=3, agg_id_range_end=5, size=2, actor_admin_key=9)],
            commands=[
                "linkagg lacp agg 3 actor admin-key 9",
                "linkagg lacp agg 4 actor admin-key 9",
                "linkagg lacp agg 5 size 2 actor admin-key 9",
            ],
        )

    def test_a_new_size_creates_the_link_aggregate_again(self):
        self.run_module(
            changed=True,
            config=[dict(agg_id=3, size=4)],
            commands=[
                "no linkagg lacp agg 3",
                "linkagg lacp agg 3 size 4 admin-state enable actor admin-key 34",
            ],
        )

    def test_overridden(self):
        self.run_module(
            changed=True,
            state="overridden",
            config=[dict(agg_id=3, size=2)],
            commands=[
                "no linkagg lacp agg 2",
                "no linkagg lacp agg 4",
                "no linkagg lacp agg 3 actor admin-key",
            ],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(agg_id=10)], commands=[])
        self.run_module(
            changed=True,
            state="deleted",
            config=[dict(agg_id=3)],
            commands=["no linkagg lacp agg 3"],
        )

    def test_refused_values(self):
        for bad in (dict(agg_id=20), dict(agg_id=20, size=2, multi_chassis_active=True)):
            self.run_module(failed=True, config=[bad])
