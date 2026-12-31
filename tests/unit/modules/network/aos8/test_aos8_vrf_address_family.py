# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_vrf_address_family

from .aos8_module import TestAos8ResourceModule


class TestAos8VrfAddressFamilyModule(TestAos8ResourceModule):
    module = aos8_vrf_address_family
    fixture = "aos8_vrf_address_family.txt"

    @staticmethod
    def vrf(name, **family):
        return dict(name=name, address_families=[dict(family, afi="ipv4")])

    def entries(self):
        return [
            self.vrf("default", **{"import": [dict(vrf="RED"), dict(isid=1500, route_map="R1")]}),
            self.vrf(
                "RED",
                export=dict(to_all_vrfs=False),
                **{"import": [dict(vrf="default"), dict(evi=5000)]}
            ),
            self.vrf("BLUE", distance=100, export=dict(to_all_vrfs=True, route_map="R1")),
        ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.entries())

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.entries(), commands=[])

    def test_replaced_without_an_export(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=[
                self.vrf("RED", **{"import": [dict(evi=5000, route_map="R1")]}),
                dict(name="BLUE"),
            ],
            commands=[
                "vrf RED no ip import vrf default",
                "vrf RED no ip export",
                "vrf BLUE no ip export",
                "vrf BLUE ip route-pref import 210",
                "vrf RED no ip import evi 5000",
                "vrf RED ip import evi 5000 route-map R1",
            ],
            sort=True,
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(name="GREEN")], commands=[])
        self.assertEqual(len(self.run_module(changed=True, state="deleted")["commands"]), 7)
