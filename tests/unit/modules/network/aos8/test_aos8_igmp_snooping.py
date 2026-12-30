# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_igmp_snooping

from .aos8_module import TestAos8ResourceModule


class TestAos8IgmpSnoopingModule(TestAos8ResourceModule):
    module = aos8_igmp_snooping
    fixture = "aos8_igmp_snooping.txt"

    CONFIG = dict(
        snooping=True,
        vlans=[
            dict(vlan_id=110, snooping=True, querier=True, version=3, query_max_response_time=5),
            dict(vlan_id=111, querier=False),
        ],
    )

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.CONFIG)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.CONFIG, commands=[])

    def test_merged(self):
        self.run_module(
            changed=True,
            config=dict(vlans=[dict(vlan_id=111, snooping=False, last_member_query_interval=2)]),
            commands=[
                "ip multicast vlan 111 admin-state disable",
                "ip multicast vlan 111 last-member-query-interval 20",
            ],
        )

    def test_replaced(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=dict(vlans=[dict(vlan_id=110, querier=False)]),
            commands=[
                "no ip multicast vlan 110 admin-state",
                "no ip multicast vlan 110 version",
                "ip multicast vlan 110 querying disable",
                "no ip multicast vlan 110 query-response-interval",
            ],
        )

    def test_overridden(self):
        self.run_module(
            changed=True,
            state="overridden",
            config=dict(vlans=self.CONFIG["vlans"][:1]),
            commands=["no ip multicast vlan 111 querying", "no ip multicast admin-state"],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=dict(vlans=[dict(vlan_id=9)]), commands=[])
        commands = ["no ip multicast vlan 111 querying"]
        config = dict(vlans=[dict(vlan_id=111)])
        self.run_module(changed=True, state="deleted", config=config, commands=commands)

    def test_refused_values(self):
        for bad in (dict(query_interval=0), dict(query_max_response_time=6554), dict(version=4)):
            self.run_module(failed=True, config=dict(vlans=[dict(bad, vlan_id=110)]))
