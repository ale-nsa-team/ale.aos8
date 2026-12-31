# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_linkagg_lacp_agg_actor_system_id

from .aos8_module import TestAos8ResourceModule


class TestAos8LinkaggLacpAggActorSystemIdModule(TestAos8ResourceModule):
    module = aos8_linkagg_lacp_agg_actor_system_id
    fixture = "aos8_linkagg_lacp_agg_actor_system_id.txt"

    ENTRIES = [{"agg_id": 2, "actor_system_id": "00:20:da:81:d5:b0"}]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_existing_and_new_in_the_same_list(self):
        for state in ("merged", "replaced"):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True,
                state=state,
                config=[self.ENTRIES[0], {"agg_id": 4, "actor_system_id": "00:20:da:81:d5:c2"}],
                commands=["linkagg lacp agg 4 actor system-id 00:20:da:81:d5:c2"],
            )

    def test_change(self):
        self.run_module(
            changed=True,
            config=[{"agg_id": 2, "actor_system_id": "00:20:da:81:d5:c2"}],
            commands=["linkagg lacp agg 2 actor system-id 00:20:da:81:d5:c2"],
        )

    def test_overridden(self):
        commands = self.run_module(
            changed=True,
            state="overridden",
            config=[{"agg_id": 4, "actor_system_id": "00:20:da:81:d5:c2"}],
        )["commands"]
        self.assertEqual(
            commands,
            [
                "no linkagg lacp agg 2 actor system-id",
                "linkagg lacp agg 4 actor system-id 00:20:da:81:d5:c2",
            ],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[{"agg_id": 4}], commands=[])
        self.run_module(
            changed=True,
            state="deleted",
            config=[{"agg_id": 2}],
            commands=["no linkagg lacp agg 2 actor system-id"],
        )

    def test_value_left_out(self):
        self.run_module(failed=True, config=[{"agg_id": 4}])
