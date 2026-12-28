# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_service_vxlan

from .aos8_module import TestAos8ResourceModule


class TestAos8ServiceVxlanModule(TestAos8ResourceModule):
    module = aos8_service_vxlan
    fixture = "aos8_service_vxlan.txt"

    EVPN = dict(vrf_name="RED", bgp_evpn="enable", vlan_xlation="enable")
    ENTRIES = [
        dict(service_id=130, vxlan_id=1300, admin_state="enable"),
        dict(
            service_id=131,
            vxlan_id=1310,
            multicast_mode="head-end",
            description="c",
            admin_state="disable",
        ),
        dict(
            EVPN,
            service_id=100,
            vxlan_id=1000,
            multicast_mode="head-end",
            description="a: admin-state disable",
            remove_ingress_tag="enable",
            admin_state="enable",
            igmp_mld_proxy=dict(
                enabled=True,
                mld_proxy="disable",
                smet_capability="disable",
                smet_on_multihome="all",
            ),
        ),
        dict(
            EVPN,
            service_id=110,
            vxlan_id=1100,
            admin_state="disable",
            bridge_type="vlan-based",
            broadcast="disable",
            unknown_unicast="enable",
            route_targets=[
                dict(direction="export", value="1.1.1.2:102"),
                dict(direction="both", value="65001:100"),
            ],
        ),
        dict(
            EVPN,
            service_id=150,
            vxlan_id=1500,
            vpn_type="fabric-vpn",
            admin_state="enable",
            oism="enable",
            igmp_mld_proxy=dict(enabled=True),
            redist_source_vrf=[dict(vrf_name="EXT"), dict(vrf_name="OTHER", route_map="R1")],
        ),
    ]

    def test_routes_of_the_own_vrf(self):
        entry = dict(
            service_id=150,
            bgp_evpn="enable",
            vpn_type="fabric-vpn",
            redist_source_vrf=[dict(vrf_name="RED")],
        )
        self.run_module(config=[entry], commands=[])

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_default_values_are_no_change(self):
        entry = dict(service_id=130, vxlan_id_dotted="0.5.20", vrf_default=True, bgp_evpn="disable")
        self.run_module(
            config=[dict(entry, multicast_mode="hybrid", vlan_xlation="disable")], commands=[]
        )
        self.run_module(config=[dict(service_id=100, vlan_xlation="enable")], commands=[])

    def test_change_and_disable(self):
        self.run_module(
            changed=True,
            config=[dict(service_id=100, multicast_mode="tandem", admin_state="disable")],
            commands=[
                "vrf RED service 100 admin-state disable",
                "vrf RED service 100 multicast-mode tandem",
            ],
        )

    def test_change_and_enable(self):
        self.run_module(
            changed=True,
            config=[dict(service_id=131, multicast_mode="tandem", admin_state="enable")],
            commands=["service 131 multicast-mode tandem", "service 131 admin-state enable"],
        )

    def test_replaced(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=[dict(service_id=150)],
            commands=[
                "vrf RED no service 150 redist source-vrf EXT",
                "vrf RED no service 150 redist source-vrf OTHER",
                "vrf RED service 150 oism disable",
                "vrf RED service 150 vpn-type default",
                "vrf RED service 150 igmp-mld-proxy disable",
            ],
        )

    def test_overridden_leaves_other_types(self):
        commands = [
            "service 130",
            "vrf RED service 100",
            "vrf RED service 110",
            "vrf RED service 150",
        ]
        commands += ["vrf RED service 150 redist source-vrf " + name for name in ("EXT", "OTHER")]
        self.run_module(
            changed=True,
            state="overridden",
            config=self.ENTRIES[1:2],
            commands=[text.replace("service", "no service") for text in commands],
            sort=True,
        )

    def test_new_evpn_service_with_every_option(self):
        self.run_module(
            changed=True,
            config=[
                dict(
                    service_id=200,
                    vxlan_id=2000,
                    vrf_name="RED",
                    bgp_evpn="enable",
                    vpn_type="fabric-vpn",
                    oism="enable",
                    igmp_mld_proxy=dict(mld_proxy="disable"),
                    route_targets=[dict(direction="both", value="65001:9")],
                    redist_source_vrf=[dict(vrf_name="EXT")],
                ),
            ],
            commands=[
                "vrf RED service 200 vxlan vnid 2000 bgp-evpn enable vlan-xlation enable vpn-type fabric-vpn",
                "vrf RED service 200 oism enable",
                "vrf RED service 200 redist source-vrf EXT all-routes",
                "vrf RED service 200 admin-state disable",
                "vrf RED service 200 bgp-evpn route-target both 65001:9",
                "vrf RED service 200 admin-state enable",
                "vrf RED service 200 igmp-mld-proxy enable smet-on-multihome df",
                "vrf RED service 200 igmp-mld-proxy enable igmp-proxy enable mld-proxy disable smet-capability enable",
            ],
        )

    def test_merged_adds_to_the_lists(self):
        self.run_module(
            changed=True,
            config=[
                dict(service_id=110, route_targets=[dict(direction="import", value="65001:7")]),
                dict(service_id=150, redist_source_vrf=[dict(vrf_name="OTHER")]),
            ],
            commands=[
                "vrf RED service 110 bgp-evpn route-target import 65001:7",
                "vrf RED no service 150 redist source-vrf OTHER",
                "vrf RED service 150 redist source-vrf OTHER all-routes",
            ],
        )

    def test_proxy_arp(self):
        self._data += "vrf RED service 100 proxy-arp arp-suppression disable\n"
        entry = dict(service_id=100, proxy_arp=dict(arp_probe="disable"))
        commands = ["vrf RED service 100 proxy-arp arp-probe disable"]
        self.run_module(changed=True, config=[entry], commands=commands)
        self.connection.edit_config.reset_mock()
        entry = dict(service_id=100, proxy_arp=dict(arp_suppression="complete"))
        commands = ["vrf RED service 100 proxy-arp arp-suppression complete"]
        self.run_module(changed=True, config=[entry], commands=commands)

    def test_unmanaged_value_of_proxy_arp(self):
        line = "vrf RED service 100 proxy-arp "
        self._data += line + "arp-suppression towards-network\n"
        for value in ("disable", "complete"):
            entry = dict(service_id=100, proxy_arp=dict(arp_suppression=value))
            self.run_module(
                changed=True, config=[entry], commands=[line + "arp-suppression " + value]
            )
            self.connection.edit_config.reset_mock()
        entry = dict(service_id=100, proxy_arp=dict(arp_probe="disable"))
        self.run_module(changed=True, config=[entry], commands=[line + "arp-probe disable"])

    def test_evpn_options_need_evpn(self):
        self.run_module(failed=True, config=[dict(service_id=130, oism="enable")])

    def test_deleted_range(self):
        self.run_module(state="deleted", config=[dict(service_id=170)], commands=[])
        self.run_module(
            changed=True,
            state="deleted",
            config=[dict(service_id=100, service_id_range_end=120)],
            commands=["vrf RED no service 110", "vrf RED no service 100"],
            sort=True,
        )

    def test_refused_values(self):
        for bad, message in (
            (dict(service_id=170, vxlan_id=9), "vpls service"),
            (dict(service_id=999), "needs vxlan_id"),
            (dict(service_id=130, vxlan_id=9), "cannot change"),
            (dict(service_id=130, vrf_name="RED"), "in the VRF default"),
            (dict(service_id=1, service_id_range_end=3, vxlan_id=5), "3 services and 1"),
        ):
            self.assertIn(message, self.run_module(failed=True, config=[bad])["msg"])
