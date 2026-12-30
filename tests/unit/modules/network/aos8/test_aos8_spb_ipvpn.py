# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_spb_ipvpn

from .aos8_module import TestAos8ResourceModule


class TestAos8SpbIpvpnModule(TestAos8ResourceModule):
    module = aos8_spb_ipvpn
    fixture = "aos8_spb_ipvpn.txt"

    ENTRIES = [
        dict(
            isid=10500,
            address_families=[
                dict(
                    afi="ipv4",
                    binds=[
                        dict(vrf="USERS", gateway="198.51.100.1"),
                        dict(vrf="GUESTS", gateway="198.51.100.1", route_map="RM1"),
                    ],
                    redistribute=[dict(vrf="default", route_map="R 2"), dict(isid=10501)],
                ),
            ],
        ),
        dict(
            isid=10502,
            address_families=[
                dict(afi="ipv4", binds=[dict(vrf="default", gateway="192.0.2.1", route_map="R 2")]),
            ],
        ),
    ]

    @staticmethod
    def entry(isid, **family):
        return [dict(isid=isid, address_families=[family])]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_new_gateway(self):
        config = self.entry(10500, binds=[dict(vrf="USERS", gateway="198.51.100.9")])
        commands = [
            "no spb ipvpn bind vrf USERS isid 10500 gateway 198.51.100.1",
            "spb ipvpn bind vrf USERS isid 10500 gateway 198.51.100.9 all-routes",
        ]
        self.run_module(changed=True, config=config, commands=commands)

    def test_bind_becomes_a_redistribution(self):
        config = self.entry(10502, redistribute=[dict(vrf="default")])
        commands = [
            "no spb ipvpn bind vrf default isid 10502 gateway 192.0.2.1",
            "spb ipvpn redist source-vrf default destination-isid 10502 all-routes",
        ]
        self.run_module(changed=True, state="replaced", config=config, commands=commands)

    def test_replaced_with_nothing_left(self):
        commands = ["no spb ipvpn bind vrf default isid 10502 gateway 192.0.2.1"]
        self.run_module(
            changed=True, state="replaced", config=[dict(isid=10502)], commands=commands
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(isid=10501)], commands=[])
        commands = [
            "no spb ipvpn redist source-vrf default destination-isid 10500",
            "no spb ipvpn redist source-isid 10501 destination-isid 10500",
            "no spb ipvpn bind vrf USERS isid 10500 gateway 198.51.100.1",
            "no spb ipvpn bind vrf GUESTS isid 10500 gateway 198.51.100.1",
        ]
        config = [dict(isid=10500)]
        self.run_module(changed=True, state="deleted", config=config, commands=commands, sort=True)

    def test_refused_values(self):
        for bad in (
            [dict(isid=255)],
            self.entry(10500, redistribute=[dict(route_map="RM1")]),
            self.entry(10500, redistribute=[dict(vrf="A", isid=300)]),
            self.entry(10500, binds=[dict(vrf="USERS", gateway="198.51.100.1", route_map="R 2")]),
        ):
            self.run_module(failed=True, config=bad)
