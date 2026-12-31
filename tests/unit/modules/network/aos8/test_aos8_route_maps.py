# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_route_maps

from .aos8_module import TestAos8ResourceModule


class TestAos8RouteMapsModule(TestAos8ResourceModule):
    module = aos8_route_maps
    fixture = "aos8_route_maps.txt"

    NORTH = dict(
        vrf="NORTH",
        route_map="DC-TO-WAN",
        entries=[
            dict(
                sequence=10,
                action="permit",
                match=dict(ip=dict(address=dict(prefix_lists=["DC-SUBNETS"]))),
                set=dict(metric=dict(value=10, effect="replace")),
            ),
        ],
    )
    LINE = 'ip route-map "DC-TO-WAN" sequence-number 10 '

    @staticmethod
    def one(**entry):
        entry.setdefault("sequence", 10)
        return [dict(vrf="NORTH", route_map="DC-TO-WAN", entries=[entry])]

    def entries(self):
        return self.run_module(state="gathered")["gathered"]

    def test_gathered(self):
        found = self.entries()
        self.assertEqual([item["route_map"] for item in found], ["ALL", "DC-TO-WAN"])
        self.assertEqual(found[1], self.NORTH)
        first, second = found[0]["entries"]
        self.assertEqual(second, dict(sequence=40, action="deny"))
        metrics = [dict(value=20, deviation=5), dict(value=40)]
        self.assertEqual(first["match"]["metrics"], metrics)
        self.assertEqual(
            first["match"]["ipv6"]["next_hop"],
            dict(
                prefix_lists=["ROUTERS6"],
                prefixes=[
                    dict(prefix="fe80::/64", action="permit"),
                    dict(prefix="fe80::9/128", action="deny"),
                ],
            ),
        )
        self.assertEqual(
            first["match"]["route_types"], ["internal", "type-1", "level-1", "level-2"]
        )
        self.assertEqual(first["match"]["route_names"], ["ROUTE 1", "ROUTE2"])
        self.assertEqual(
            first["match"]["ip"]["address"]["prefixes"][1],
            dict(prefix="10.2.0.0/16", action="deny", le=32),
        )
        self.assertEqual(first["set"]["community"], dict(number=["65000:100"]))
        self.assertEqual(first["set"]["ipv6"], dict(next_hop=dict(address="2001:db8::9")))

    def test_gathered_data_given_back_changes_nothing(self):
        entries = self.entries()
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=entries, commands=[])

    def test_merged_metric(self):
        config = self.one(set=dict(metric=dict(effect="add")))
        commands = [
            "vrf NORTH " + self.LINE + "set metric 10 effect add",
        ]
        self.run_module(changed=True, config=config, commands=commands)

    def test_replaced(self):
        config = self.one(match=dict(tags=[5]))
        self.run_module(
            changed=True,
            state="replaced",
            config=config,
            commands=[
                "vrf NORTH " + self.LINE + "match tag 5",
                "vrf NORTH no " + self.LINE + 'match ip-address "DC-SUBNETS"',
                "vrf NORTH no " + self.LINE + "set metric 10 effect replace",
            ],
        )

    def test_overridden(self):
        config = [dict(route_map="ALL", entries=[dict(sequence=40, action="deny")])]
        commands = [
            'no ip route-map "ALL" sequence-number 30',
            'vrf NORTH no ip route-map "DC-TO-WAN"',
        ]
        self.run_module(
            changed=True, state="overridden", config=config, commands=commands, sort=True
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(route_map="OTHER")], commands=[])
        self.run_module(
            changed=True,
            state="deleted",
            config=[dict(route_map="ALL", entries=[dict(sequence=40)])],
            commands=['no ip route-map "ALL" sequence-number 40'],
        )

    def test_deleted_all(self):
        commands = ['no ip route-map "ALL"', 'vrf NORTH no ip route-map "DC-TO-WAN"']
        self.run_module(changed=True, state="deleted", commands=commands, sort=True)

    def test_refused_values(self):
        prefixes = [
            dict(prefix="10.0.0.0/8", le=16),
            dict(prefix="10.0.0.0/8", action="deny", aggregate=True),
            dict(prefix="2001:db8::/32"),
        ]
        for bad in [dict(match=dict(ip=dict(address=dict(prefixes=[x])))) for x in prefixes] + [
            dict(sequence=101),
            dict(set=dict(metric=dict(value=0))),
            dict(sequence=11, set=dict(metric=dict(effect="add"))),
        ]:
            self.run_module(failed=True, config=self.one(**bad))
        self.run_module(failed=True, config=[dict(route_map="A" * 21)])
