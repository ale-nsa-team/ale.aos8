# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_service_igmp_mld_proxy

from .aos8_module import TestAos8ResourceModule


class TestAos8ServiceIgmpMldProxyModule(TestAos8ResourceModule):
    module = aos8_service_igmp_mld_proxy
    fixture = "aos8_service_igmp_mld_proxy.txt"

    ENTRIES = [
        dict(
            service_id=100,
            vrf_name="RED",
            igmp_mld_proxy="enable",
            mld_proxy="disable",
            smet_capability="disable",
            smet_on_multihome="all",
        ),
        dict(service_id=150, vrf_name="RED", igmp_mld_proxy="enable"),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_disabled_already(self):
        config = [dict(service_id=110, igmp_mld_proxy="disable", mld_proxy="enable")]
        self.run_module(config=config, commands=[])
        self.run_module(state="deleted", config=[dict(service_id=110)], commands=[])

    def test_disable(self):
        self.run_module(
            changed=True,
            config=[dict(service_id=100, igmp_mld_proxy="disable")],
            commands=["vrf RED service 100 igmp-mld-proxy disable"],
        )

    def test_refused_values(self):
        for bad in (
            dict(service_id=110, igmp_proxy="enable"),
            dict(service_id=999, igmp_mld_proxy="enable"),
            dict(service_id=100, igmp_mld_proxy="enable", vrf_name="BLUE"),
        ):
            self.run_module(failed=True, config=[bad])
