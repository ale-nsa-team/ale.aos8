# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_facts module
"""


class FactsArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_facts module"""

    choices = [
        "all",
        "bfd_global",
        "bfd_interfaces",
        "bgp",
        "bgp_address_family",
        "bgp_global",
        "evpn_global",
        "hostname",
        "igmp_snooping",
        "interfaces",
        "ip_anycast_gateway_mac",
        "ip_bfd_admin_state",
        "ip_bfd_echo_interval",
        "ip_bfd_interface",
        "ip_bfd_interface_admin_state",
        "ip_bfd_receive",
        "ip_bfd_transmit",
        "ip_bgp_address_family_evpn",
        "ip_bgp_admin_state",
        "ip_bgp_autonomous_system",
        "ip_bgp_bfd_state",
        "ip_bgp_client_to_client_reflection",
        "ip_bgp_cluster_id",
        "ip_bgp_evpn_fabric_autonomous_system",
        "ip_bgp_neighbor",
        "ip_bgp_neighbor_activate_evpn",
        "ip_bgp_neighbor_admin_state",
        "ip_bgp_neighbor_bfd_state",
        "ip_bgp_neighbor_ebgp_multihop",
        "ip_bgp_neighbor_evpn_nbr_type_fabric",
        "ip_bgp_neighbor_remote_as",
        "ip_bgp_neighbor_route_reflector_client",
        "ip_bgp_neighbor_ttl_security",
        "ip_bgp_neighbor_update_source",
        "ip_export",
        "ip_import",
        "ip_interface",
        "ip_interface_anycast_gateway_address",
        "ip_interface_rtr_port",
        "ip_load_bgp",
        "ip_load_ospf",
        "ip_ospf_admin_state",
        "ip_ospf_area",
        "ip_ospf_bfd_state",
        "ip_ospf_interface",
        "ip_ospf_interface_admin_state",
        "ip_ospf_interface_area",
        "ip_ospf_interface_bfd_state",
        "ip_ospf_interface_type",
        "ip_ospf_spf_timer",
        "ip_pim_interface",
        "ip_router_router_id",
        "ip_static_route",
        "l2_interfaces",
        "l3_interfaces",
        "lacp_interfaces",
        "lag_interfaces",
        "linkagg_lacp_agg_actor_admin_key",
        "linkagg_lacp_agg_actor_system_id",
        "linkagg_lacp_agg_size",
        "linkagg_lacp_port_actor_admin_key",
        "linkagg_lacp_port_actor_system_id",
        "linkagg_static_agg_size",
        "linkagg_static_port_agg",
        "lldp_global",
        "logging_global",
        "ntp",
        "ospf_interfaces",
        "ospfv2",
        "prefix_lists",
        "radius_servers",
        "route_maps",
        "service_access",
        "service_bgp_evpn",
        "service_bgp_evpn_node_type",
        "service_bgp_evpn_route_target",
        "service_bgp_evpn_site_id_pod_id",
        "service_igmp_mld_proxy",
        "service_redist_source_vrf",
        "service_sap",
        "service_vpls",
        "service_vxlan",
        "static_routes",
        "switch_security",
        "trap_managers",
        "vlan_members_tagged",
        "vlans",
        "vrf",
        "vrf_address_family",
    ]

    argument_spec = {
        "gather_subset": {"type": "list", "elements": "str", "default": ["min"]},
        "gather_network_resources": {"type": "list", "elements": "str", "choices": choices},
    }
