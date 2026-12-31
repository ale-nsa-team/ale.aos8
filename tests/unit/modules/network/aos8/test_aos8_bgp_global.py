# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_bgp_global

from .aos8_module import TestAos8ResourceModule


class TestAos8BgpGlobalModule(TestAos8ResourceModule):
    module = aos8_bgp_global
    fixture = "aos8_bgp_global.txt"

    CONFIG = dict(
        as_number="65001",
        evpn_fabric_as_number="1000",
        client_to_client_reflection=True,
        cluster_id="1.1.1.1",
        bfd=True,
        admin_state="enable",
        neighbors=[
            dict(
                neighbor_address="1.1.1.20",
                remote_as="65021",
                update_source="Loopback0",
                peer_type="fabric",
                route_reflector_client=True,
                ttl_security=2,
                bfd=True,
                admin_state="enable",
            ),
            dict(neighbor_address="1.1.1.30", admin_state="disable"),
            dict(
                neighbor_address="1.1.1.40",
                remote_as="65040",
                ebgp_multihop=5,
                admin_state="disable",
            ),
        ],
        vrfs=[
            dict(
                vrf="RED",
                as_number="65099",
                admin_state="disable",
                neighbors=[
                    dict(neighbor_address="3.3.3.3", remote_as="65098", admin_state="disable"),
                ],
            ),
        ],
    )

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.CONFIG)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.CONFIG, commands=[])

    def test_other_forms_of_the_same_values(self):
        neighbor = dict(neighbor_address="1.1.1.30", remote_as="1", peer_type="default", bfd=False)
        self.run_module(config=dict(neighbors=[neighbor]), commands=[])

    def test_multihop_takes_the_place_of_ttl_security(self):
        config = dict(self.CONFIG["neighbors"][0], ebgp_multihop=3)
        del config["ttl_security"]
        neighbors = [config] + self.CONFIG["neighbors"][1:]
        self.run_module(
            changed=True,
            state="replaced",
            config=dict(self.CONFIG, neighbors=neighbors),
            commands=[
                "ip bgp neighbor 1.1.1.20 no ttl-security",
                "ip bgp neighbor 1.1.1.20 ebgp-multihop 3",
            ],
        )

    def test_interop(self):
        line = "ip bgp evpn interop remote-vtep-discovery mac-ip-prefix-routes"
        config = dict(evpn_interop_vtep_discovery=True)
        self.run_module(changed=True, config=config, commands=[line + " enable"])
        self.connection.edit_config.reset_mock()
        self._data += "\n%s enable\n" % line
        gathered = self.run_module(state="gathered")["gathered"]
        self.assertEqual(gathered, dict(self.CONFIG, evpn_interop_vtep_discovery=True))
        self.run_module(state="replaced", config=gathered, commands=[])
        commands = [line + " disable"]
        self.run_module(changed=True, state="replaced", config=self.CONFIG, commands=commands)

    def test_bgp_is_disabled_first(self):
        self.run_module(
            changed=True,
            config=dict(as_number="65002", admin_state="disable"),
            commands=["ip bgp admin-state disable", "ip bgp autonomous-system 65002"],
        )

    def test_bgp_between_two_sites_in_a_vrf(self):
        self._data = ""
        neighbors = [
            dict(
                neighbor_address=address,
                remote_as="65002",
                timers=dict(keepalive=3, holdtime=9),
                admin_state="enable",
            )
            for address in ("10.37.0.3", "10.37.0.4")
        ]
        vrf = dict(vrf="USERS", as_number="65001", admin_state="enable", neighbors=neighbors)
        lines = """
            ip load bgp
            ip bgp autonomous-system 65001
            ip bgp neighbor 10.37.0.3
            ip bgp neighbor 10.37.0.3 remote-as 65002
            ip bgp neighbor 10.37.0.3 timers 3 9
            ip bgp neighbor 10.37.0.3 admin-state enable
            ip bgp neighbor 10.37.0.4
            ip bgp neighbor 10.37.0.4 remote-as 65002
            ip bgp neighbor 10.37.0.4 timers 3 9
            ip bgp neighbor 10.37.0.4 admin-state enable
            ip bgp admin-state enable
        """
        # the name of the VRF is in front of every command
        commands = ["vrf USERS " + line.strip() for line in lines.split("\n") if line.strip()]
        self.run_module(changed=True, config=dict(vrfs=[vrf]), commands=commands)
        self._data = "\n".join(commands)
        self.connection.edit_config.reset_mock()
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=dict(vrfs=[vrf]), commands=[])

    def test_replaced_keeps_the_other_vrfs(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=dict(vrfs=[dict(vrf="RED", admin_state="disable")]),
            commands=["vrf RED no ip bgp neighbor 3.3.3.3"],
        )

    def test_overridden_removes_the_other_vrfs(self):
        config = dict((key, value) for key, value in self.CONFIG.items() if key != "vrfs")
        self.run_module(
            changed=True,
            state="overridden",
            config=config,
            commands=["vrf RED no ip bgp neighbor 3.3.3.3", "vrf RED ip bgp autonomous-system 1"],
        )

    def test_deleted_neighbor_of_a_vrf(self):
        config = dict(vrfs=[dict(vrf="RED", neighbors=[dict(neighbor_address="3.3.3.3")])])
        commands = ["vrf RED no ip bgp neighbor 3.3.3.3"]
        self.run_module(changed=True, state="deleted", config=config, commands=commands)

    def test_deleted_vrf_alone(self):
        config = dict(vrfs=[dict(vrf="RED")])
        result = self.run_module(changed=True, state="deleted", config=config)
        self.assertEqual([x for x in result["commands"] if not x.startswith("vrf RED ")], [])

    def test_router_id(self):
        self._data += """
ip router router-id 1.1.1.20
vrf RED ip router router-id 3.3.3.1
vrf BLUE ip router router-id 4.4.4.1
"""
        red = dict(self.CONFIG["vrfs"][0], router_id="3.3.3.1")
        config = dict(self.CONFIG, router_id="1.1.1.20", vrfs=[red])
        self.assertEqual(self.run_module(state="gathered")["gathered"], config)
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=config, commands=[])
            self.run_module(state=state, config=self.CONFIG, commands=[])
        vrf = dict(vrf="RED", router_id="3.3.3.9")
        commands = ["vrf RED ip router router-id 3.3.3.9"]
        self.run_module(changed=True, config=dict(vrfs=[vrf]), commands=commands)
        self.connection.edit_config.reset_mock()
        commands = self.run_module(changed=True, state="deleted")["commands"]
        self.assertEqual([line for line in commands if "router-id" in line], [])

    def test_order_when_bgp_starts(self):
        self._data = ""
        vrf = dict(
            vrf="RED",
            router_id="3.3.3.1",
            as_number="65001",
            admin_state="enable",
        )
        commands = [
            "vrf RED ip load bgp",
            "vrf RED ip router router-id 3.3.3.1",
            "vrf RED ip bgp autonomous-system 65001",
            "vrf RED ip bgp admin-state enable",
        ]
        self.run_module(changed=True, config=dict(vrfs=[vrf]), commands=commands)

    def test_router_id_that_is_not_valid(self):
        for bad in ("10.1.1", "0.0.0.0", "300.1.1.1"):
            self.run_module(failed=True, config=dict(router_id=bad))

    def test_deleted(self):
        commands = self.run_module(changed=True, state="deleted")["commands"]
        self.assertEqual(commands[0], "ip bgp admin-state disable")
        self.assertLess(
            commands.index("ip bgp cluster-id 0.0.0.0"),
            commands.index("no ip bgp client-to-client reflection"),
        )
        self.assertIn("no ip bgp neighbor 1.1.1.40", commands)

    def test_bgp_is_loaded(self):
        self._data = ""
        commands = ["ip load bgp", "ip bgp autonomous-system 65001"]
        self.run_module(changed=True, config=dict(as_number="65001"), commands=commands)

    def test_refused_values(self):
        for bad in (dict(ebgp_multihop=5, ttl_security=5), dict(ebgp_multihop=5)):
            self.run_module(
                failed=True, config=dict(neighbors=[dict(bad, neighbor_address="1.1.1.20")])
            )
