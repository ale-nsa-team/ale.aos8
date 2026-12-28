# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_bgp_address_family

from .aos8_module import TestAos8ResourceModule


class TestAos8BgpAddressFamilyModule(TestAos8ResourceModule):
    module = aos8_bgp_address_family
    fixture = "aos8_bgp_address_family.txt"

    ACTIVE = dict(neighbor_address="1.1.1.20", activate=True)

    def family(self, *neighbors, **options):
        return dict(
            address_family=[dict(options, afi="l2vpn", safi="evpn", neighbors=list(neighbors))]
        )

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.family(self.ACTIVE))

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.family(self.ACTIVE), commands=[])

    def test_not_active_already(self):
        neighbor = dict(neighbor_address="1.1.1.30", activate=False)
        self.run_module(config=self.family(neighbor), commands=[])

    def test_vrf(self):
        self.run_module(
            changed=True,
            config=self.family(dict(neighbor_address="3.3.3.3"), vrf="RED"),
            commands=[
                "vrf RED ip bgp address-family evpn",
                "vrf RED ip bgp neighbor 3.3.3.3 activate-evpn",
            ],
        )

    def test_replaced(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=self.family(dict(neighbor_address="1.1.1.30")),
            commands=[
                "no ip bgp neighbor 1.1.1.20 activate-evpn",
                "ip bgp neighbor 1.1.1.30 activate-evpn",
            ],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=self.family(vrf="RED"), commands=[])
        commands = ["no ip bgp neighbor 1.1.1.20 activate-evpn", "no ip bgp address-family evpn"]
        self.run_module(changed=True, state="deleted", config=self.family(), commands=commands)

    def test_unknown_neighbor(self):
        self.run_module(failed=True, config=self.family(dict(neighbor_address="3.3.3.3")))
