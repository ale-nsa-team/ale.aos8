.. _ale.aos8.aos8_facts_module:

ale.aos8.aos8_facts
*******************

**Collect facts from AOS 8 devices**

Version added: 1.0.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- Collects facts from an Alcatel-Lucent Enterprise OmniSwitch running AOS 8.
- Basic facts about the switch are returned with the prefix ``ansible_net_``.
- The configuration handled by the resource modules is returned under ``ansible_network_resources``.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 22 14 20 44

   * - Parameter
     - Type
     - Choices / default
     - Comments
   * - ``gather_network_resources``
     - list / elements=str
     - ``all``, ``bfd_global``, ``bfd_interfaces``, ``bgp``, ``bgp_address_family``, ``bgp_global``, ``evpn_global``, ``hostname``, ``igmp_snooping``, ``interfaces``, ``ip_anycast_gateway_mac``, ``ip_bfd_admin_state``, ``ip_bfd_echo_interval``, ``ip_bfd_interface``, ``ip_bfd_interface_admin_state``, ``ip_bfd_receive``, ``ip_bfd_transmit``, ``ip_bgp_address_family_evpn``, ``ip_bgp_admin_state``, ``ip_bgp_autonomous_system``, ``ip_bgp_bfd_state``, ``ip_bgp_client_to_client_reflection``, ``ip_bgp_cluster_id``, ``ip_bgp_evpn_fabric_autonomous_system``, ``ip_bgp_neighbor``, ``ip_bgp_neighbor_activate_evpn``, ``ip_bgp_neighbor_admin_state``, ``ip_bgp_neighbor_bfd_state``, ``ip_bgp_neighbor_ebgp_multihop``, ``ip_bgp_neighbor_evpn_nbr_type_fabric``, ``ip_bgp_neighbor_remote_as``, ``ip_bgp_neighbor_route_reflector_client``, ``ip_bgp_neighbor_ttl_security``, ``ip_bgp_neighbor_update_source``, ``ip_export``, ``ip_import``, ``ip_interface``, ``ip_interface_anycast_gateway_address``, ``ip_interface_rtr_port``, ``ip_load_bgp``, ``ip_load_ospf``, ``ip_ospf_admin_state``, ``ip_ospf_area``, ``ip_ospf_bfd_state``, ``ip_ospf_interface``, ``ip_ospf_interface_admin_state``, ``ip_ospf_interface_area``, ``ip_ospf_interface_bfd_state``, ``ip_ospf_interface_type``, ``ip_ospf_spf_timer``, ``ip_pim_interface``, ``ip_router_router_id``, ``ip_static_route``, ``l2_interfaces``, ``l3_interfaces``, ``lacp_interfaces``, ``lag_interfaces``, ``linkagg_lacp_agg_actor_admin_key``, ``linkagg_lacp_agg_actor_system_id``, ``linkagg_lacp_agg_size``, ``linkagg_lacp_port_actor_admin_key``, ``linkagg_lacp_port_actor_system_id``, ``linkagg_static_agg_size``, ``linkagg_static_port_agg``, ``lldp_global``, ``logging_global``, ``ntp``, ``ospf_interfaces``, ``ospfv2``, ``prefix_lists``, ``radius_servers``, ``route_maps``, ``service_access``, ``service_bgp_evpn``, ``service_bgp_evpn_node_type``, ``service_bgp_evpn_route_target``, ``service_bgp_evpn_site_id_pod_id``, ``service_igmp_mld_proxy``, ``service_redist_source_vrf``, ``service_sap``, ``service_spb``, ``service_vpls``, ``service_vxlan``, ``spb_global``, ``spb_interfaces``, ``spb_ipvpn``, ``static_routes``, ``switch_security``, ``trap_managers``, ``vlan_members_tagged``, ``vlans``, ``vrf``, ``vrf_address_family``, ``vrrp_interfaces``
     - Selects the resources whose configuration is collected. ``all`` collects every resource. The data of each resource has the format of the ``config`` option of the resource module with the same name. No resource is collected when this option is left out.
   * - ``gather_subset``
     - list / elements=str
     - Default: ``["min"]``
     - Selects the basic facts to collect. ``min`` and ``all`` both collect the model, software version, system name and system description of the switch. Give both ``!all`` and ``!min`` to collect no basic facts.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.

Examples
--------

.. code-block:: yaml

    - name: Collect the basic facts
      ale.aos8.aos8_facts:
        gather_subset: min

    - name: Collect the VLANs and the system name, without basic facts
      ale.aos8.aos8_facts:
        gather_subset:
          - '!all'
          - '!min'
        gather_network_resources:
          - vlans
          - hostname

    - name: Collect the basic facts and every resource
      ale.aos8.aos8_facts:
        gather_subset: all
        gather_network_resources: all

    - name: Collect only the bgp resource
      ale.aos8.aos8_facts:
        gather_subset:
          - '!all'
          - '!min'
        gather_network_resources:
          - bgp

    - name: Collect only the hostname resource
      ale.aos8.aos8_facts:
        gather_subset:
          - '!all'
          - '!min'
        gather_network_resources:
          - hostname

    - name: Collect only the l2_interfaces resource
      ale.aos8.aos8_facts:
        gather_subset:
          - '!all'
          - '!min'
        gather_network_resources:
          - l2_interfaces

    - name: Collect only the l3_interfaces resource
      ale.aos8.aos8_facts:
        gather_subset:
          - '!all'
          - '!min'
        gather_network_resources:
          - l3_interfaces

    - name: Collect only the ntp resource
      ale.aos8.aos8_facts:
        gather_subset:
          - '!all'
          - '!min'
        gather_network_resources:
          - ntp

    - name: Collect only the ospfv2 resource
      ale.aos8.aos8_facts:
        gather_subset:
          - '!all'
          - '!min'
        gather_network_resources:
          - ospfv2

    - name: Collect only the radius_servers resource
      ale.aos8.aos8_facts:
        gather_subset:
          - '!all'
          - '!min'
        gather_network_resources:
          - radius_servers

    - name: Collect only the static_routes resource
      ale.aos8.aos8_facts:
        gather_subset:
          - '!all'
          - '!min'
        gather_network_resources:
          - static_routes

    - name: Collect only the switch_security resource
      ale.aos8.aos8_facts:
        gather_subset:
          - '!all'
          - '!min'
        gather_network_resources:
          - switch_security

    - name: Collect only the trap_managers resource
      ale.aos8.aos8_facts:
        gather_subset:
          - '!all'
          - '!min'
        gather_network_resources:
          - trap_managers

    - name: Collect only the vlans resource
      ale.aos8.aos8_facts:
        gather_subset:
          - '!all'
          - '!min'
        gather_network_resources:
          - vlans

Return values
-------------

.. list-table::
   :header-rows: 1
   :widths: 22 14 20 44

   * - Key
     - Type
     - Returned
     - Description
   * - ``ansible_net_gather_network_resources``
     - list
     - always
     - The resources that were collected. Sample: ``["vlans", "hostname"]``
   * - ``ansible_net_gather_subset``
     - list
     - when basic facts are collected
     - The basic fact subsets that were collected. Sample: ``["default"]``
   * - ``ansible_net_hostname``
     - str
     - when basic facts are collected
     - System name of the switch.
   * - ``ansible_net_model``
     - str
     - when basic facts are collected
     - Model of the switch.
   * - ``ansible_net_network_os``
     - str
     - when basic facts are collected
     - Network operating system of the switch.
   * - ``ansible_net_system``
     - str
     - when basic facts are collected
     - System description of the switch.
   * - ``ansible_net_version``
     - str
     - when basic facts are collected
     - AOS release running on the switch.
   * - ``ansible_network_resources``
     - dict
     - always
     - The configuration of the collected resources, one key for each resource. Sample: ``{"hostname": {"hostname": "val-os1"}}``

Authors
-------

- Samuel Yip Kah Yean (@samuelyip74)
- Mathias Guillemot (@mathias-gt)
