# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_prefix_lists

from .aos8_module import TestAos8ResourceModule


class TestAos8PrefixListsModule(TestAos8ResourceModule):
    module = aos8_prefix_lists
    fixture = "aos8_prefix_lists.txt"

    CAMPUS = dict(
        name="CAMPUS",
        entries=[
            dict(prefix="172.16.0.0/12", action="permit", le=32),
            dict(prefix="172.20.0.0/16", action="deny"),
        ],
    )
    NORTH = dict(
        vrf="NORTH",
        afi="ipv4",
        prefix_lists=[
            dict(
                name="CAMPUS", entries=[dict(prefix="10.0.0.0/8", action="permit", aggregate=True)]
            ),
        ],
    )
    NORTH6 = dict(
        vrf="NORTH",
        afi="ipv6",
        prefix_lists=[
            dict(name="V6", entries=[dict(prefix="2001:db8:1::/48", action="permit")]),
        ],
    )
    ENTRIES = [dict(afi="ipv4", prefix_lists=[dict(name="EMPTY"), CAMPUS]), NORTH, NORTH6]

    @staticmethod
    def one(*entries, **family):
        family.setdefault("afi", "ipv4")
        return [dict(family, prefix_lists=[dict(name="CAMPUS", entries=list(entries))])]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_merged_keeps_what_is_not_given(self):
        self.run_module(config=self.one(dict(prefix="172.16.9.9/12")), commands=[])
        commands = [
            'ip access-list "CAMPUS" address 172.16.0.0/12 action deny redist-control all-subnets'
        ]
        config = self.one(dict(prefix="172.16.0.0/12", action="deny"))
        self.run_module(changed=True, config=config, commands=commands)

    def test_replaced_selects_the_exact_route(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=self.one(dict(prefix="172.16.0.0/12")),
            commands=[
                'ip access-list "CAMPUS" address 172.16.0.0/12 action permit redist-control no-subnets',
                'no ip access-list "CAMPUS" address 172.20.0.0/16',
            ],
        )

    def test_overridden(self):
        self.run_module(
            changed=True,
            state="overridden",
            config=[dict(vrf="default", afi="ipv6", prefix_lists=[dict(name="NEW")])],
            commands=[
                'ipv6 access-list "NEW"',
                'no ip access-list "EMPTY"',
                'no ip access-list "CAMPUS"',
                'vrf NORTH no ip access-list "CAMPUS"',
                'vrf NORTH no ipv6 access-list "V6"',
            ],
        )

    def test_deleted(self):
        config = [dict(vrf="NORTH", afi="ipv4", prefix_lists=[dict(name="OTHER")])]
        self.run_module(state="deleted", config=config, commands=[])
        self.run_module(
            changed=True,
            state="deleted",
            config=[dict(vrf="NORTH", afi="ipv4")],
            commands=['vrf NORTH no ip access-list "CAMPUS"'],
        )

    def test_refused_values(self):
        for bad in (
            dict(prefix="10.0.0.0/8", le=16),
            dict(prefix="10.0.0.0/8", le=32, aggregate=True),
            dict(prefix="10.0.0.0/8", action="deny", aggregate=True),
            dict(prefix="10.0.0.0"),
            dict(prefix="10.0.0.0/33"),
            dict(prefix="2001:db8::/32"),
        ):
            self.run_module(failed=True, config=self.one(bad))
        # aggregate cannot be added to a prefix that is refused
        bad = dict(prefix="172.20.0.0/16", aggregate=True)
        self.run_module(failed=True, config=self.one(bad))
        config = [dict(afi="ipv4", prefix_lists=[dict(name="A" * 21)])]
        self.run_module(failed=True, config=config)
