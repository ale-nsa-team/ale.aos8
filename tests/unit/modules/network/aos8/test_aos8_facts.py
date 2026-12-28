# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type


from unittest.mock import MagicMock, patch

from ansible_collections.ale.aos8.plugins.modules import aos8_facts
from ansible_collections.ale.aos8.tests.unit.modules.utils import set_module_args

from .aos8_module import TestAos8Module, load_fixture


FIXTURES = {
    "show vlan": "aos8_vlans.txt",
    "show vlan members": "aos8_l2_interfaces.txt",
    'show configuration snapshot | grep "ip interface"': "aos8_l3_interfaces.txt",
    "show configuration snapshot | grep '^system name'": "aos8_hostname.txt",
    'show configuration snapshot | grep "aaa radius-server"': "aos8_radius_servers.txt",
    'show configuration snapshot | grep "snmp station"': "aos8_trap_managers.txt",
    'show configuration snapshot | grep "aaa authentication"': "aos8_switch_security.txt",
    "show configuration snapshot ip-routing": "aos8_static_routes.txt",
    "show configuration snapshot ospf": "aos8_ospfv2.txt",
    "show configuration snapshot bgp": "aos8_ip_bgp_neighbor.txt",
    "show configuration snapshot ntp": "aos8_ntp.txt",
    "show configuration snapshot chassis": "aos8_vrf.txt",
    "show configuration snapshot ip": "aos8_ip_interface.txt aos8_ip_anycast_gateway_mac.txt",
    "show configuration snapshot vlan": "aos8_vlan_members_tagged.txt",
    "show configuration snapshot bfd": "aos8_ip_bfd_transmit.txt",
    "show configuration snapshot linkagg": "aos8_linkagg_static_agg_size.txt",
    "show configuration snapshot ipmr": "aos8_ip_pim_interface.txt",
    "show configuration snapshot svcmgr": "aos8_service_vxlan.txt",
}
RESOURCES = sorted(
    ["bgp", "hostname", "l2_interfaces", "l3_interfaces", "ntp", "ospfv2", "radius_servers"]
    + ["static_routes", "switch_security", "trap_managers", "vlans"]
    + ["bfd_global", "bfd_interfaces", "bgp_address_family", "bgp_global"]
    + ["evpn_global", "ip_anycast_gateway_mac", "ip_bfd_admin_state", "ip_bfd_echo_interval"]
    + ["ip_bfd_interface", "ip_bfd_interface_admin_state", "ip_bfd_receive", "ip_bfd_transmit"]
    + ["ip_bgp_address_family_evpn", "ip_bgp_admin_state", "ip_bgp_autonomous_system", "ip_bgp_bfd_state"]
    + ["ip_bgp_client_to_client_reflection", "ip_bgp_cluster_id", "ip_bgp_evpn_fabric_autonomous_system", "ip_bgp_neighbor"]
    + ["ip_bgp_neighbor_activate_evpn", "ip_bgp_neighbor_admin_state", "ip_bgp_neighbor_bfd_state", "ip_bgp_neighbor_ebgp_multihop"]
    + ["ip_bgp_neighbor_evpn_nbr_type_fabric", "ip_bgp_neighbor_remote_as", "ip_bgp_neighbor_route_reflector_client", "ip_bgp_neighbor_ttl_security"]
    + ["ip_bgp_neighbor_update_source", "ip_export", "ip_import", "ip_interface"]
    + ["ip_interface_anycast_gateway_address", "ip_interface_rtr_port", "ip_load_bgp", "ip_load_ospf"]
    + ["ip_ospf_admin_state", "ip_ospf_area", "ip_ospf_bfd_state", "ip_ospf_interface"]
    + ["ip_ospf_interface_admin_state", "ip_ospf_interface_area", "ip_ospf_interface_bfd_state", "ip_ospf_interface_type"]
    + ["ip_ospf_spf_timer", "ip_pim_interface", "ip_router_router_id", "ip_static_route"]
    + ["lacp_interfaces", "lag_interfaces", "linkagg_lacp_agg_actor_admin_key", "linkagg_lacp_agg_actor_system_id"]
    + ["linkagg_lacp_agg_size", "linkagg_lacp_port_actor_admin_key", "linkagg_lacp_port_actor_system_id", "linkagg_static_agg_size"]
    + ["linkagg_static_port_agg", "ospf_interfaces", "service_access", "service_bgp_evpn"]
    + ["service_bgp_evpn_node_type", "service_bgp_evpn_route_target", "service_bgp_evpn_site_id_pod_id", "service_igmp_mld_proxy"]
    + ["service_redist_source_vrf", "service_sap", "service_vpls", "service_vxlan"]
    + ["vlan_members_tagged", "vrf", "vrf_address_family"],
)


class TestAos8FactsModule(TestAos8Module):
    module = aos8_facts

    def setUp(self):
        super(TestAos8FactsModule, self).setUp()
        self.connection = MagicMock()
        self.connection.get.side_effect = lambda command: "\n".join(
            load_fixture(name) for name in FIXTURES[command].split()
        )
        self._patches = [
            patch(
                "ansible_collections.ansible.netcommon.plugins.module_utils.network.common."
                "facts.facts.get_resource_connection",
                return_value=self.connection,
            ),
            patch(
                "ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.legacy.base.run_commands",
                side_effect=lambda module, commands: [load_fixture("aos8_show_system.txt")],
            ),
        ]
        for item in self._patches:
            item.start()

    def tearDown(self):
        super(TestAos8FactsModule, self).tearDown()
        for item in self._patches:
            item.stop()

    def facts(self, **args):
        set_module_args(args)
        return self.execute_module()["ansible_facts"]

    def test_default_collects_basic_facts_only(self):
        facts = self.facts()
        self.assertEqual(facts["ansible_net_model"], "OS687024-SIM")
        self.assertEqual(facts["ansible_net_version"], "8.11.162.R01")
        self.assertEqual(facts["ansible_net_hostname"], "val-os1")
        self.assertEqual(facts["ansible_net_network_os"], "aos8")
        self.assertEqual(
            facts["ansible_net_system"],
            "Alcatel-Lucent Enterprise OS687024-SIM 8.11.162.R01 GA, August 19, 2026.",
        )
        self.assertEqual(facts["ansible_network_resources"], {})

    def test_no_basic_facts(self):
        facts = self.facts(gather_subset=["!all", "!min"], gather_network_resources=["hostname"])
        self.assertNotIn("ansible_net_version", facts)
        self.assertEqual(facts["ansible_network_resources"], {"hostname": {"hostname": "val-os1"}})

    def test_all_resources(self):
        facts = self.facts(gather_subset=["all"], gather_network_resources=["all"])
        self.assertEqual(sorted(facts["ansible_network_resources"]), RESOURCES)
        self.assertEqual(facts["ansible_net_version"], "8.11.162.R01")
        self.assertEqual(len(facts["ansible_network_resources"]["vlans"]), 4)
        self.assertEqual(facts["ansible_network_resources"]["bgp"]["as_number"], "65001")

    def test_each_resource_alone(self):
        for resource in RESOURCES:
            facts = self.facts(gather_subset=["!all", "!min"], gather_network_resources=[resource])
            self.assertEqual(list(facts["ansible_network_resources"]), [resource])
            self.assertTrue(facts["ansible_network_resources"][resource], resource)

    def test_unknown_resource_fails(self):
        set_module_args(dict(gather_network_resources=["port_security"]))
        self.execute_module(failed=True)
