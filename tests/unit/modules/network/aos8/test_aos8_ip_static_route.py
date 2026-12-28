# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_static_route

from .aos8_module import TestAos8ResourceModule


class TestAos8IpStaticRouteModule(TestAos8ResourceModule):
    module = aos8_ip_static_route
    fixture = "aos8_ip_static_route.txt"

    def test_gathered(self):
        gathered = self.run_module(state="gathered")["gathered"]
        self.assertEqual(len(gathered), 7)
        self.assertEqual(
            gathered[2],
            {
                "destination": "10.51.0.0/24",
                "null_route": False,
                "gateway": "10.20.0.9",
                "metric": 1,
                "tag": 10,
                "name": "R One",
            },
        )
        self.assertEqual(gathered[6]["vrf_name"], "RED")

    def test_gathered_data_given_back_changes_nothing(self):
        gathered = self.run_module(state="gathered")["gathered"]
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=gathered, commands=[])

    def test_notations(self):
        for text in (
            "10.52.0.0/24",
            "10.52.0.0 255.255.255.0",
            "10.52.0.0 mask 255.255.255.0",
            "10.52.0.0/255.255.255.0",
        ):
            self.run_module(config=[dict(destination=text, null_route=True)], commands=[])
            self.run_module(config=[dict(destination=text, gateway="null")], commands=[])

    def test_existing_and_new_in_either_order(self):
        old = dict(destination="10.53.0.0/24", interface="t20")
        new = dict(destination="10.99.0.1", gateway="10.20.0.1")
        for config in ([old, new], [new, old]):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True,
                config=config,
                commands=["ip static-route 10.99.0.1/32 gateway 10.20.0.1 metric 1"],
            )

    def test_metric_change(self):
        self.run_module(
            changed=True,
            config=[dict(destination="10.50.0.0/24", gateway="10.20.0.9", metric=2)],
            commands=["ip static-route 10.50.0.0/24 gateway 10.20.0.9 metric 2"],
        )

    def test_replaced_only_touches_the_destination(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=[dict(destination="10.50.0.0/24", gateway="10.20.0.9", metric=5)],
            commands=["no ip static-route 10.50.0.0/24 gateway 10.20.0.8"],
        )

    def test_replaced_clears_the_tag_and_the_name(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=[dict(destination="10.51.0.0/24", gateway="10.20.0.9")],
            commands=[
                "no ip static-route 10.51.0.0/24 gateway 10.20.0.9",
                "ip static-route 10.51.0.0/24 gateway 10.20.0.9 metric 1",
            ],
        )

    def test_deleted(self):
        self.run_module(
            changed=True,
            state="deleted",
            config=[dict(destination="10.50.0.0/24")],
            commands=[
                "no ip static-route 10.50.0.0/24 gateway 10.20.0.9",
                "no ip static-route 10.50.0.0/24 gateway 10.20.0.8",
            ],
            sort=True,
        )

    def test_deleted_one_next_hop(self):
        self.run_module(
            changed=True,
            state="deleted",
            config=[dict(destination="10.50.0.0/24", gateway="10.20.0.8")],
            commands=["no ip static-route 10.50.0.0/24 gateway 10.20.0.8"],
        )

    def test_deleted_in_the_right_vrf(self):
        self.run_module(state="deleted", config=[dict(destination="10.56.0.0/24")], commands=[])
        self.run_module(
            state="deleted", config=[dict(destination="10.50.0.0/24", vrf_name="RED")], commands=[]
        )

    def test_refused_values(self):
        for bad in (
            dict(destination="10.0.0.0/24"),
            dict(destination="10.0.0.0/24", gateway="1.1.1.1", null_route=True),
            dict(destination="10.0.0.0/33", gateway="1.1.1.1"),
            dict(destination="10.0.0.0 255.0.255.0", gateway="1.1.1.1"),
        ):
            self.run_module(failed=True, config=[bad])
