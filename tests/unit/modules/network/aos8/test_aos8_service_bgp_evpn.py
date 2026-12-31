# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_service_bgp_evpn

from .aos8_module import TestAos8ResourceModule


class TestAos8ServiceBgpEvpnModule(TestAos8ResourceModule):
    module = aos8_service_bgp_evpn
    fixture = "aos8_service_bgp_evpn.txt"

    ENTRIES = [
        dict(service_id=100, vrf="RED", bgp_evpn="enable", igmp_mld_proxy="enable"),
        dict(
            service_id=110,
            vrf="RED",
            bgp_evpn="enable",
            bridge_type="vlan-based",
            broadcast="disable",
            unknown_unicast="enable",
        ),
        dict(
            service_id=150,
            vrf="RED",
            bgp_evpn="enable",
            vpn_type="fabric-vpn",
            oism="enable",
            igmp_mld_proxy="enable",
            redist_source_vrf=[dict(vrf_name="EXT"), dict(vrf_name="OTHER", route_map="R1")],
        ),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_own_vrf(self):
        entry = dict(service_id=150, redist_source_vrf=[dict(vrf_name="RED")])
        self.run_module(config=[entry], commands=[])
        self._data = self._data.replace("source-vrf OTHER", "source-vrf RED")
        commands = ["vrf RED no service 150 redist source-vrf RED"]
        self.run_module(changed=True, config=[entry], commands=commands)

    def test_disabled_service_is_not_enabled(self):
        self.run_module(
            changed=True,
            config=[dict(service_id=110, bridge_type="enhanced-vlan-bundle")],
            commands=["vrf RED service 110 bridge-type enhanced-vlan-bundle"],
        )

    def test_fabric_service_and_back(self):
        self.run_module(
            changed=True,
            config=[
                dict(service_id=110, bridge_type="enhanced-vlan-bundle", vpn_type="fabric-vpn"),
                dict(service_id=150, bridge_type="vlan-based", vpn_type="default", oism="disable"),
            ],
            commands=[
                "vrf RED service 110 bridge-type enhanced-vlan-bundle",
                "vrf RED service 110 vpn-type fabric-vpn",
                "vrf RED service 150 admin-state disable",
                "vrf RED service 150 oism disable",
                "vrf RED service 150 vpn-type default",
                "vrf RED service 150 bridge-type vlan-based",
                "vrf RED service 150 admin-state enable",
            ],
        )

    def test_deleted(self):
        self.run_module(
            changed=True,
            state="deleted",
            config=[dict(service_id=150)],
            commands=[
                "vrf RED no service 150 redist source-vrf EXT",
                "vrf RED no service 150 redist source-vrf OTHER",
                "vrf RED service 150 oism disable",
                "vrf RED service 150 vpn-type default",
                "vrf RED service 150 igmp-mld-proxy disable",
            ],
        )

    def test_routes_of_a_vrf(self):
        self.run_module(
            changed=True,
            config=[
                dict(
                    service_id=150, redist_source_vrf=[dict(vrf_name="OTHER"), dict(vrf_name="EXT")]
                ),
                dict(
                    service_id=100, vpn_type="fabric-vpn", redist_source_vrf=[dict(vrf_name="EXT")]
                ),
            ],
            commands=[
                "vrf RED no service 150 redist source-vrf OTHER",
                "vrf RED service 150 redist source-vrf OTHER all-routes",
                "vrf RED service 100 vpn-type fabric-vpn",
                "vrf RED service 100 redist source-vrf EXT all-routes",
            ],
        )
        self.connection.edit_config.reset_mock()
        self.run_module(
            changed=True,
            state="replaced",
            config=[dict(self.ENTRIES[2], redist_source_vrf=[dict(vrf_name="EXT")])],
            commands=["vrf RED no service 150 redist source-vrf OTHER"],
        )

    def test_proxy_arp(self):
        self._data += "vrf RED service 100 proxy-arp arp-suppression disable\n"
        self._data += "vrf RED service 100 proxy-arp arp-unknown-options reply\n"
        self._data += "vrf RED service 100 proxy-arp arp-unknown-options unicast-forward enable\n"
        self._data += "vrf RED service 100 proxy-arp arp-probe disable\n"
        options = dict(
            arp_suppression="disable",
            arp_probe="disable",
            arp_unknown_options="reply",
            unicast_forward="enable",
        )
        gathered = self.run_module(state="gathered")["gathered"]
        self.assertEqual(gathered[0]["proxy_arp"], options)
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=gathered, commands=[])
        self.run_module(
            changed=True,
            config=[
                dict(service_id=100, proxy_arp=dict(arp_suppression="complete")),
                dict(
                    service_id=110, proxy_arp=dict(arp_suppression="complete", arp_probe="enable")
                ),
                dict(service_id=150, proxy_arp=dict(arp_suppression="disable")),
            ],
            commands=[
                "vrf RED service 100 proxy-arp arp-suppression complete",
                "vrf RED service 150 proxy-arp arp-suppression disable",
            ],
        )
        self.connection.edit_config.reset_mock()
        self.run_module(
            changed=True,
            state="replaced",
            config=[dict(service_id=100, igmp_mld_proxy="enable")],
            commands=[
                "vrf RED service 100 proxy-arp arp-suppression complete",
                "vrf RED service 100 proxy-arp arp-probe enable",
                "vrf RED service 100 proxy-arp arp-unknown-options discard",
                "vrf RED service 100 proxy-arp arp-unknown-options unicast-forward disable",
            ],
        )

    def test_unmanaged_value_of_proxy_arp(self):
        self._data += "vrf RED service 100 proxy-arp arp-suppression towards-network\n"
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)
        for value in ("disable", "complete"):
            commands = ["vrf RED service 100 proxy-arp arp-suppression %s" % value]
            config = [dict(service_id=100, proxy_arp=dict(arp_suppression=value))]
            self.run_module(changed=True, config=config, commands=commands)
            self.connection.edit_config.reset_mock()
        commands = ["vrf RED service 100 proxy-arp arp-suppression complete"]
        self.run_module(changed=True, state="replaced", config=self.ENTRIES, commands=commands)
        # an option that the task does not name keeps its value
        self.connection.edit_config.reset_mock()
        self.run_module(config=self.ENTRIES, commands=[])

    def test_refused_values(self):
        for bad in (dict(service_id=999, oism="enable"), dict(service_id=100, vrf="BLUE")):
            self.run_module(failed=True, config=[bad])
