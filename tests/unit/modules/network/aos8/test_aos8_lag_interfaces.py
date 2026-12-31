# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_lag_interfaces

from .aos8_module import TestAos8ResourceModule


class TestAos8LagInterfacesModule(TestAos8ResourceModule):
    module = aos8_lag_interfaces
    fixture = "aos8_lag_interfaces.txt"

    def entries(self):
        return self.run_module(state="gathered")["gathered"]

    def test_gathered(self):
        found = dict((item["agg_id"], item) for item in self.entries())
        self.assertEqual(sorted(found), [2, 3, 4, 10, 12])
        self.assertEqual(
            found[10],
            dict(
                agg_id=10,
                type="static",
                size=4,
                name="LAG A",
                admin_state="enable",
                members=[dict(member="1/1/5")],
            ),
        )
        self.assertEqual(found[3]["members"], [dict(member="1/1/8")])
        # port 1/1/7 has the key 100, which no link aggregate has
        self.assertNotIn("members", found[2])

    def test_gathered_data_given_back_changes_nothing(self):
        entries = self.entries()
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=entries, commands=[])

    def test_two_link_aggregates_swap_a_port(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=[
                dict(agg_id=10, size=4, name="LAG A", members=[dict(member="1/1/6")]),
                dict(
                    agg_id=12,
                    size=4,
                    hash="destination-mac",
                    admin_state="disable",
                    members=[dict(member="1/1/5")],
                ),
            ],
            commands=[
                "no linkagg static port 1/1/5",
                "no linkagg static port 1/1/6",
                "linkagg static port 1/1/6 agg 10",
                "linkagg static port 1/1/5 agg 12",
            ],
        )

    def test_new_key_moves_the_ports(self):
        self.run_module(
            changed=True,
            config=[dict(agg_id=3, actor_admin_key=35)],
            commands=[
                "no linkagg lacp port 1/1/8",
                "linkagg lacp agg 3 actor admin-key 35",
                "linkagg lacp port 1/1/8 actor admin-key 35",
            ],
        )

    def test_new_type(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=[dict(agg_id=3, type="static", size=2, members=[dict(member="1/1/8")])],
            commands=[
                "no linkagg lacp port 1/1/8",
                "no linkagg lacp agg 3",
                "linkagg static agg 3 size 2 admin-state enable",
                "linkagg static port 1/1/8 agg 3",
            ],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(agg_id=99)], commands=[])
        commands = ["no linkagg static port 1/1/6", "no linkagg static agg 12"]
        self.run_module(changed=True, state="deleted", config=[dict(agg_id=12)], commands=commands)

    def test_refused_values(self):
        port = [dict(member="1/1/1")]
        for bad in (
            dict(agg_id=9, size=2),
            dict(agg_id=9, type="static"),
            dict(agg_id=9, type="lacp", size=2, members=port),
            dict(agg_id=10, partner_admin_key=1),
        ):
            self.run_module(failed=True, config=[bad])
