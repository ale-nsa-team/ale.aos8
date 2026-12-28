# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_vlan_members_tagged

from .aos8_module import TestAos8ResourceModule


class TestAos8VlanMembersTaggedModule(TestAos8ResourceModule):
    module = aos8_vlan_members_tagged
    fixture = "aos8_vlan_members_tagged.txt"

    def entry(self, vlan, port, **kwargs):
        return dict(vlan_id=vlan, member_type="port", port=port, **kwargs)

    def test_gathered(self):
        gathered = self.run_module(state="gathered")["gathered"]
        self.assertEqual(len(gathered), 5)
        self.assertEqual(gathered[0], self.entry(20, "1/1/5", port_range_end="6"))
        self.assertEqual(gathered[1], self.entry(20, "1/1/25A"))
        self.assertEqual(gathered[2], dict(vlan_id=20, member_type="linkagg", agg_id=5))

    def test_gathered_data_given_back_changes_nothing(self):
        gathered = self.run_module(state="gathered")["gathered"]
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=gathered, commands=[])

    def test_merged_sends_only_what_is_missing(self):
        self.run_module(
            changed=True,
            config=[self.entry(20, "1/1/5", vlan_id_range_end=22, port_range_end="7")],
            commands=[
                "vlan 20-21 members port 1/1/7 tagged",
                "vlan 22 members port 1/1/6-7 tagged",
            ],
        )

    def test_existing_and_new_in_either_order(self):
        old, new = self.entry(20, "1/1/5"), self.entry(20, "1/1/8")
        for config in ([old, new], [new, old]):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True, config=config, commands=["vlan 20 members port 1/1/8 tagged"]
            )

    def test_replaced(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=[self.entry(20, "1/1/6"), self.entry(20, "1/1/25B")],
            commands=[
                "no vlan 20 members port 1/1/5",
                "no vlan 20 members port 1/1/25A",
                "no vlan 20 members linkagg 5",
                "vlan 20 members port 1/1/25B tagged",
            ],
        )

    def test_deleted_all(self):
        self.run_module(
            changed=True,
            state="deleted",
            commands=[
                "no vlan 20-21 members port 1/1/5-6",
                "no vlan 20 members port 1/1/25A",
                "no vlan 20 members linkagg 5",
                "no vlan 22 members port 1/1/5",
            ],
        )

    def test_deleted_leaves_untagged_members_alone(self):
        self.run_module(state="deleted", config=[self.entry(22, "1/1/9")], commands=[])

    def test_refused_values(self):
        for bad in (
            dict(vlan_id=1, member_type="port"),
            dict(vlan_id=1, member_type="linkagg"),
            self.entry(1, "x"),
            self.entry(1, "1/1/5", port_range_end="4"),
            self.entry(1, "1/1/5", port_range_end="1/2/8"),
            self.entry(5, "1/1/5", vlan_id_range_end=4),
            dict(vlan_id=1, member_type="linkagg", agg_id=5, agg_id_range_end=4),
        ):
            self.run_module(failed=True, config=[bad])

    def test_check_mode_does_not_configure(self):
        result = self.run_module_check(config=[self.entry(22, "1/1/6")])
        self.assertEqual(result["commands"], ["vlan 22 members port 1/1/6 tagged"])
