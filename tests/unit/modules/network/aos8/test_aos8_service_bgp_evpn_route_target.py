# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_service_bgp_evpn_route_target

from .aos8_module import TestAos8ResourceModule


class TestAos8ServiceBgpEvpnRouteTargetModule(TestAos8ResourceModule):
    module = aos8_service_bgp_evpn_route_target
    fixture = "aos8_service_bgp_evpn_route_target.txt"

    TARGETS = [
        dict(direction="export", value="1.1.1.2:102"),
        dict(direction="both", value="65001:100"),
    ]
    ENTRIES = [
        dict(service_id=100, vrf="RED", route_target_mode="auto"),
        dict(service_id=110, vrf="RED", route_target_mode="manual", route_targets=TARGETS),
        dict(service_id=150, vrf="RED", route_target_mode="auto"),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_order_does_not_matter(self):
        self.run_module(
            state="replaced",
            config=[dict(service_id=110, route_targets=self.TARGETS[::-1])],
            commands=[],
        )

    def test_automatic(self):
        for state in ("merged", "replaced", "deleted"):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True,
                state=state,
                config=[dict(service_id=110), dict(service_id=100)],
                commands=["vrf RED service 110 bgp-evpn route-target auto"],
            )

    def test_refused_values(self):
        bad = dict(service_id=110, route_target_mode="auto", route_targets=self.TARGETS)
        self.run_module(failed=True, config=[bad])
        bad = dict(service_id=100, route_target_mode="manual")
        for state in ("replaced", "overridden"):
            self.run_module(failed=True, state=state, config=[bad])

    def test_manual_mode_alone_keeps_the_route_targets(self):
        for number in (100, 110):
            config = [dict(service_id=number, vrf="RED", route_target_mode="manual")]
            self.run_module(config=config, commands=[])
