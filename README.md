# Alcatel-Lucent Enterprise AOS 8 Collection

[![Collection Tests](https://github.com/ale-nsa-team/ale.aos8/actions/workflows/tests.yml/badge.svg?branch=master)](https://github.com/ale-nsa-team/ale.aos8/actions/workflows/tests.yml)

The Ansible Alcatel-Lucent Enterprise AOS 8 collection includes a variety of Ansible content to help automate the management of Alcatel-Lucent Enterprise OmniSwitch network appliances running AOS 8.

This collection has been tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.

## Requirements

- Python 3.10 or later.
- The `ansible.netcommon` collection, version 6.1.0 or later.
- The Python package `ansible-pylibssh`, listed in the collection's [requirements.txt](https://github.com/ale-nsa-team/ale.aos8/blob/master/requirements.txt).

<!--start requires_ansible-->
## Ansible version compatibility

This collection has been tested against the following Ansible versions: **>=2.16.0**.

Plugins and modules within a collection may be tested with only specific Ansible versions.
A collection may contain metadata that identifies these versions.
PEP440 is the schema used to describe the versions of Ansible.
<!--end requires_ansible-->

### Supported connections

The Alcatel-Lucent Enterprise AOS 8 collection supports the ``network_cli`` connection.

## Included content

<!--start collection content-->
### Cliconf plugins
Name | Description
--- | ---
[ale.aos8.aos8](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_cliconf.rst)|Use aos8 cliconf to run commands on Alcatel-Lucent Enterprise AOS 8 devices

### Modules
Name | Description
--- | ---
[ale.aos8.aos8_bfd_global](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_bfd_global_module.rst)|Resource module to configure BFD on the switch
[ale.aos8.aos8_bfd_interfaces](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_bfd_interfaces_module.rst)|Resource module to configure BFD interfaces
[ale.aos8.aos8_bgp](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_bgp_module.rst)|Resource module to configure BGP
[ale.aos8.aos8_bgp_address_family](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_bgp_address_family_module.rst)|Resource module to configure the address families of BGP
[ale.aos8.aos8_bgp_global](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_bgp_global_module.rst)|Resource module to configure BGP and its neighbors
[ale.aos8.aos8_command](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_command_module.rst)|Run commands on AOS 8 devices
[ale.aos8.aos8_config](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_config_module.rst)|Send configuration lines to AOS 8 devices
[ale.aos8.aos8_config_backup](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_config_backup_module.rst)|Read what describes a configuration backup
[ale.aos8.aos8_evpn_global](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_evpn_global_module.rst)|Resource module to configure the place of a switch in an EVPN fabric
[ale.aos8.aos8_facts](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_facts_module.rst)|Collect facts from AOS 8 devices
[ale.aos8.aos8_hostname](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_hostname_module.rst)|Resource module to configure the system name
[ale.aos8.aos8_igmp_snooping](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_igmp_snooping_module.rst)|Resource module to configure IGMP snooping
[ale.aos8.aos8_image_info](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_image_info_module.rst)|List the AOS image files of a switch
[ale.aos8.aos8_interfaces](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_interfaces_module.rst)|Resource module to configure the settings of ports
[ale.aos8.aos8_ip_anycast_gateway_mac](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_anycast_gateway_mac_module.rst)|Resource module to configure the MAC address of the anycast gateways
[ale.aos8.aos8_ip_bfd_admin_state](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bfd_admin_state_module.rst)|Resource module to enable or disable BFD in a VRF
[ale.aos8.aos8_ip_bfd_echo_interval](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bfd_echo_interval_module.rst)|Resource module to configure the BFD minimum echo receive interval
[ale.aos8.aos8_ip_bfd_interface](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bfd_interface_module.rst)|Resource module to configure BFD interfaces
[ale.aos8.aos8_ip_bfd_interface_admin_state](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bfd_interface_admin_state_module.rst)|Resource module to enable or disable BFD interfaces
[ale.aos8.aos8_ip_bfd_receive](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bfd_receive_module.rst)|Resource module to configure the BFD minimum receive interval
[ale.aos8.aos8_ip_bfd_transmit](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bfd_transmit_module.rst)|Resource module to configure the BFD transmit interval
[ale.aos8.aos8_ip_bgp_address_family_evpn](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bgp_address_family_evpn_module.rst)|Resource module to configure the BGP EVPN address family
[ale.aos8.aos8_ip_bgp_admin_state](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bgp_admin_state_module.rst)|Resource module to configure the administrative state of BGP
[ale.aos8.aos8_ip_bgp_autonomous_system](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bgp_autonomous_system_module.rst)|Resource module to configure the BGP autonomous system number
[ale.aos8.aos8_ip_bgp_bfd_state](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bgp_bfd_state_module.rst)|Resource module to configure the BFD state of BGP
[ale.aos8.aos8_ip_bgp_client_to_client_reflection](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bgp_client_to_client_reflection_module.rst)|Resource module to configure the BGP route reflection
[ale.aos8.aos8_ip_bgp_cluster_id](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bgp_cluster_id_module.rst)|Resource module to configure the BGP cluster ID
[ale.aos8.aos8_ip_bgp_evpn_fabric_autonomous_system](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bgp_evpn_fabric_autonomous_system_module.rst)|Resource module to configure the EVPN fabric autonomous system number
[ale.aos8.aos8_ip_bgp_neighbor](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bgp_neighbor_module.rst)|Resource module to configure BGP neighbors
[ale.aos8.aos8_ip_bgp_neighbor_activate_evpn](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bgp_neighbor_activate_evpn_module.rst)|Resource module to configure the EVPN capability of BGP neighbors
[ale.aos8.aos8_ip_bgp_neighbor_admin_state](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bgp_neighbor_admin_state_module.rst)|Resource module to configure the administrative state of BGP neighbors
[ale.aos8.aos8_ip_bgp_neighbor_bfd_state](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bgp_neighbor_bfd_state_module.rst)|Resource module to configure the BFD state of BGP neighbors
[ale.aos8.aos8_ip_bgp_neighbor_ebgp_multihop](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bgp_neighbor_ebgp_multihop_module.rst)|Resource module to configure the EBGP multihop of BGP neighbors
[ale.aos8.aos8_ip_bgp_neighbor_evpn_nbr_type_fabric](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bgp_neighbor_evpn_nbr_type_fabric_module.rst)|Resource module to configure the EVPN fabric neighbor type of BGP neighbors
[ale.aos8.aos8_ip_bgp_neighbor_remote_as](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bgp_neighbor_remote_as_module.rst)|Resource module to configure the autonomous system number of BGP neighbors
[ale.aos8.aos8_ip_bgp_neighbor_route_reflector_client](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bgp_neighbor_route_reflector_client_module.rst)|Resource module to configure the route reflector client setting of BGP neighbors
[ale.aos8.aos8_ip_bgp_neighbor_ttl_security](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bgp_neighbor_ttl_security_module.rst)|Resource module to configure the TTL security of BGP neighbors
[ale.aos8.aos8_ip_bgp_neighbor_update_source](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_bgp_neighbor_update_source_module.rst)|Resource module to configure the update source of BGP neighbors
[ale.aos8.aos8_ip_export](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_export_module.rst)|Resource module to configure the export of routes
[ale.aos8.aos8_ip_import](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_import_module.rst)|Resource module to configure the import of routes
[ale.aos8.aos8_ip_interface](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_interface_module.rst)|Resource module to configure IP interfaces
[ale.aos8.aos8_ip_interface_anycast_gateway_address](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_interface_anycast_gateway_address_module.rst)|Resource module to configure the anycast gateway address of IP interfaces
[ale.aos8.aos8_ip_interface_rtr_port](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_interface_rtr_port_module.rst)|Resource module to configure router ports
[ale.aos8.aos8_ip_load_bgp](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_load_bgp_module.rst)|Resource module to load BGP
[ale.aos8.aos8_ip_load_ospf](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_load_ospf_module.rst)|Resource module to load OSPF
[ale.aos8.aos8_ip_ospf_admin_state](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_ospf_admin_state_module.rst)|Resource module to enable or disable OSPF in a VRF
[ale.aos8.aos8_ip_ospf_area](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_ospf_area_module.rst)|Resource module to configure OSPF areas
[ale.aos8.aos8_ip_ospf_bfd_state](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_ospf_bfd_state_module.rst)|Resource module to enable or disable BFD for OSPF in a VRF
[ale.aos8.aos8_ip_ospf_interface](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_ospf_interface_module.rst)|Resource module to configure OSPF interfaces
[ale.aos8.aos8_ip_ospf_interface_admin_state](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_ospf_interface_admin_state_module.rst)|Resource module to configure the administrative state of OSPF interfaces
[ale.aos8.aos8_ip_ospf_interface_area](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_ospf_interface_area_module.rst)|Resource module to configure the area of OSPF interfaces
[ale.aos8.aos8_ip_ospf_interface_bfd_state](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_ospf_interface_bfd_state_module.rst)|Resource module to configure the BFD state of OSPF interfaces
[ale.aos8.aos8_ip_ospf_interface_type](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_ospf_interface_type_module.rst)|Resource module to configure the type of OSPF interfaces
[ale.aos8.aos8_ip_ospf_spf_timer](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_ospf_spf_timer_module.rst)|Resource module to configure the OSPF SPF timers
[ale.aos8.aos8_ip_pim_interface](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_pim_interface_module.rst)|Resource module to configure PIM interfaces
[ale.aos8.aos8_ip_router_router_id](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_router_router_id_module.rst)|Resource module to configure the router ID
[ale.aos8.aos8_ip_static_route](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ip_static_route_module.rst)|Resource module to configure IPv4 static routes
[ale.aos8.aos8_l2_interfaces](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_l2_interfaces_module.rst)|Resource module to configure VLAN membership of ports and link aggregates
[ale.aos8.aos8_l3_interfaces](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_l3_interfaces_module.rst)|Resource module to configure IP interfaces
[ale.aos8.aos8_lacp_interfaces](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_lacp_interfaces_module.rst)|Resource module to configure the LACP options of ports
[ale.aos8.aos8_lag_interfaces](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_lag_interfaces_module.rst)|Resource module to configure link aggregates and their ports
[ale.aos8.aos8_linkagg_lacp_agg_actor_admin_key](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_linkagg_lacp_agg_actor_admin_key_module.rst)|Resource module to configure the actor administrative key of LACP link aggregates
[ale.aos8.aos8_linkagg_lacp_agg_actor_system_id](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_linkagg_lacp_agg_actor_system_id_module.rst)|Resource module to configure the actor system ID of LACP link aggregates
[ale.aos8.aos8_linkagg_lacp_agg_size](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_linkagg_lacp_agg_size_module.rst)|Resource module to configure LACP link aggregates
[ale.aos8.aos8_linkagg_lacp_port_actor_admin_key](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_linkagg_lacp_port_actor_admin_key_module.rst)|Resource module to configure LACP ports
[ale.aos8.aos8_linkagg_lacp_port_actor_system_id](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_linkagg_lacp_port_actor_system_id_module.rst)|Resource module to configure the actor system ID of LACP ports
[ale.aos8.aos8_linkagg_static_agg_size](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_linkagg_static_agg_size_module.rst)|Resource module to configure static link aggregates
[ale.aos8.aos8_linkagg_static_port_agg](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_linkagg_static_port_agg_module.rst)|Resource module to configure the ports of static link aggregates
[ale.aos8.aos8_lldp_global](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_lldp_global_module.rst)|Resource module to configure LLDP on the switch
[ale.aos8.aos8_lldp_neighbors](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_lldp_neighbors_module.rst)|Read the LLDP neighbors of a switch
[ale.aos8.aos8_logging_global](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_logging_global_module.rst)|Resource module to configure the switch log
[ale.aos8.aos8_ntp](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ntp_module.rst)|Resource module to configure NTP servers
[ale.aos8.aos8_ospf_interfaces](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ospf_interfaces_module.rst)|Resource module to configure OSPF interfaces
[ale.aos8.aos8_ospfv2](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_ospfv2_module.rst)|Resource module to configure OSPFv2
[ale.aos8.aos8_prefix_lists](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_prefix_lists_module.rst)|Resource module to configure the prefix lists used to select routes
[ale.aos8.aos8_radius_servers](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_radius_servers_module.rst)|Resource module to configure RADIUS servers
[ale.aos8.aos8_route_maps](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_route_maps_module.rst)|Resource module to configure route maps
[ale.aos8.aos8_service_access](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_service_access_module.rst)|Resource module to configure service access ports
[ale.aos8.aos8_service_bgp_evpn](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_service_bgp_evpn_module.rst)|Resource module to configure the EVPN settings of a service
[ale.aos8.aos8_service_bgp_evpn_node_type](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_service_bgp_evpn_node_type_module.rst)|Resource module to configure the role of a switch in an EVPN fabric
[ale.aos8.aos8_service_bgp_evpn_route_target](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_service_bgp_evpn_route_target_module.rst)|Resource module to configure the route targets of an EVPN service
[ale.aos8.aos8_service_bgp_evpn_site_id_pod_id](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_service_bgp_evpn_site_id_pod_id_module.rst)|Resource module to configure the site and the pod of a switch in an EVPN fabric
[ale.aos8.aos8_service_igmp_mld_proxy](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_service_igmp_mld_proxy_module.rst)|Resource module to configure the IGMP and MLD proxy of an EVPN service
[ale.aos8.aos8_service_redist_source_vrf](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_service_redist_source_vrf_module.rst)|Resource module to configure the routes that a fabric service announces
[ale.aos8.aos8_service_sap](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_service_sap_module.rst)|Resource module to configure service access points
[ale.aos8.aos8_service_spb](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_service_spb_module.rst)|Resource module to configure SPB services
[ale.aos8.aos8_service_vpls](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_service_vpls_module.rst)|Resource module to configure VPLS services
[ale.aos8.aos8_service_vxlan](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_service_vxlan_module.rst)|Resource module to configure VXLAN services
[ale.aos8.aos8_spb_global](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_spb_global_module.rst)|Resource module to configure the SPB backbone
[ale.aos8.aos8_spb_interfaces](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_spb_interfaces_module.rst)|Resource module to configure the SPB interfaces
[ale.aos8.aos8_spb_ipvpn](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_spb_ipvpn_module.rst)|Resource module to configure the L3 VPNs of SPB
[ale.aos8.aos8_static_routes](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_static_routes_module.rst)|Resource module to configure IPv4 static routes
[ale.aos8.aos8_switch_security](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_switch_security_module.rst)|Resource module to configure Authenticated Switch Access
[ale.aos8.aos8_trap_managers](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_trap_managers_module.rst)|Resource module to configure SNMP trap stations
[ale.aos8.aos8_vlan_members_tagged](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_vlan_members_tagged_module.rst)|Resource module to configure the tagged members of VLANs
[ale.aos8.aos8_vlans](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_vlans_module.rst)|Resource module to configure VLANs
[ale.aos8.aos8_vrf](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_vrf_module.rst)|Resource module to configure VRF instances
[ale.aos8.aos8_vrf_address_family](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_vrf_address_family_module.rst)|Resource module to configure the import and export of routes of a VRF
[ale.aos8.aos8_vrrp_interfaces](https://github.com/ale-nsa-team/ale.aos8/blob/master/docs/ale.aos8.aos8_vrrp_interfaces_module.rst)|Resource module to configure the VRRP virtual routers of IP interfaces

<!--end collection content-->

## Installing this collection

You can install the Alcatel-Lucent Enterprise AOS 8 collection with the Ansible Galaxy CLI:

    ansible-galaxy collection install ale.aos8

You can also include it in a `requirements.yml` file and install it with `ansible-galaxy collection install -r requirements.yml`, using the format:

```yaml
---
collections:
  - name: ale.aos8
```

## Using this collection

### Inventory

```yaml
all:
  hosts:
    switch1:
      ansible_host: 192.0.2.10
  vars:
    ansible_connection: ansible.netcommon.network_cli
    ansible_network_os: ale.aos8.aos8
    ansible_user: admin
    ansible_password: "{{ vault_switch_password }}"
    # saving to flash can take a long time
    ansible_command_timeout: 90
```

### Saving the configuration

After each change, the collection saves the configuration to flash with `write memory flash-synchro`. Two connection variables control this:

Variable | Default | Effect
--- | --- | ---
`ansible_aos_write_memory_flash` | `true` | Saves the configuration to flash after each change.
`ansible_aos_flash_synchro_flag` | `false` | Runs `copy running certified flash-synchro` after each change.

Both need `ansible_command_timeout` to be 60 seconds or more. Set `ansible_aos_write_memory_flash: false` to keep changes in the running configuration only.

The switch must run from the working directory. Changes are refused when it runs from the certified directory.

### Using modules from the collection in your playbooks

You can call modules by their Fully Qualified Collection Name (FQCN), such as `ale.aos8.aos8_vlans`.
The following example task creates two VLANs:

```yaml
---
- name: Create two VLANs
  ale.aos8.aos8_vlans:
    config:
      - vlan_id: 30
        name: Voice
      - vlan_id: 31
    state: merged
```

This collection includes [network resource modules](https://docs.ansible.com/ansible/latest/network/user_guide/network_resource_modules.html). They accept the states `merged`, `replaced`, `overridden`, `deleted`, `gathered`, `rendered` and `parsed`. The documentation of a module says when it has fewer states.

### Configuring an EVPN-VXLAN leaf

These tasks configure a leaf with one link to a spine, one port for a host, and one service with its gateway:

```yaml
---
- name: Create the interfaces of the underlay
  ale.aos8.aos8_l3_interfaces:
    config:
      - name: Loopback0
        address: 192.0.2.11
      - name: to-spine1
        address: 198.51.100.1
        mask: 255.255.255.254
        type: rtr-port
        port_id: "4001"
        rtr_port:
          port: 1/1/1
    state: merged

- name: Put them in the OSPF backbone
  ale.aos8.aos8_ospfv2:
    config:
      admin_state: enable
      areas:
        - area_id: 0.0.0.0
          interfaces:
            - interface: to-spine1
              admin_state: enable
    state: merged

- name: Configure BGP to the spine
  ale.aos8.aos8_bgp_global:
    config:
      as_number: "65001"
      neighbors:
        - neighbor_address: 192.0.2.1
          remote_as: "65001"
          update_source: Loopback0
          admin_state: enable
    state: merged

- name: Exchange the EVPN routes
  ale.aos8.aos8_bgp_address_family:
    config:
      address_family:
        - afi: l2vpn
          safi: evpn
          neighbors:
            - neighbor_address: 192.0.2.1
              activate: true
    state: merged

- name: Enable BGP, once the address family is there
  ale.aos8.aos8_bgp_global:
    config:
      admin_state: enable
    state: merged

- name: Create the VRF of the users
  ale.aos8.aos8_vrf:
    config:
      - vrf_name: USERS
    state: merged

- name: Create their service
  ale.aos8.aos8_service_vxlan:
    config:
      - service_id: 1300
        vxlan_id: 1300
        vrf_name: USERS
        bgp_evpn: enable
    state: merged

- name: Make the port of the host an access port
  ale.aos8.aos8_service_access:
    config:
      - port: 1/1/7
        vlan_xlation: enable
        evpn_ethernet_segment: enable
    state: merged

- name: Put the untagged frames of this port in the service
  ale.aos8.aos8_service_sap:
    config:
      - service_id: 1300
        vrf: USERS
        port: 1/1/7
        sap_id: "0"
    state: merged

- name: Create the gateway of the service
  ale.aos8.aos8_l3_interfaces:
    config:
      - name: users
        vrf: USERS
        address: 203.0.113.2
        mask: 255.255.255.0
        type: service
        port_id: "1300"
    state: merged
```

The access ports of an EVPN service need `evpn_ethernet_segment: enable`, and `vlan_xlation: enable` with it. The default value of both is `disable`. Without them the leaf may not announce the service to the other leaves. `aos8_service_sap` gives a warning when the Ethernet segment is missing.

### Configuring an SPB switch

These tasks configure an edge switch with two links to the fabric, one layer 2 service on a port, and one layer 3 VPN:

```yaml
---
- name: Configure the SPB backbone, the same on every switch
  ale.aos8.aos8_spb_global:
    config:
      admin_state: enable
      control_bvlan: 4001
      bvlans:
        - bvlan_id: 4001
          ect_id: 1
        - bvlan_id: 4002
          ect_id: 2
    state: merged

- name: Enable SPB on the links to the fabric
  ale.aos8.aos8_spb_interfaces:
    config:
      - port: 1/1/1
      - port: 1/1/2
    state: merged

- name: Create the services
  ale.aos8.aos8_service_spb:
    config:
      - service_id: 100
        isid: 10100
        bvlan: 4001
        description: cameras
      - service_id: 500
        isid: 10500
        bvlan: 4002
        description: VPN of the users
    state: merged

- name: Make the port of the cameras an access port
  ale.aos8.aos8_service_access:
    config:
      - port: 1/1/7
    state: merged

- name: Connect the port to its service
  ale.aos8.aos8_service_sap:
    config:
      - service_id: 100
        port: 1/1/7
        sap_id: "0"
    state: merged

- name: Create the VRF
  ale.aos8.aos8_vrf:
    config:
      - vrf_name: USERS
    state: merged

- name: Give the VRF an address in the VPN, another one on each switch
  ale.aos8.aos8_l3_interfaces:
    config:
      - name: vpn-users
        vrf: USERS
        address: 198.51.100.1
        mask: 255.255.255.0
        type: service
        port_id: "500"
    state: merged

- name: Send the routes of the VRF and use the ones of the VPN
  ale.aos8.aos8_vrf_address_family:
    config:
      - name: USERS
        address_families:
          - afi: ipv4
            export: {}
            import:
              - isid: 10500
    state: merged

- name: Bind the VRF to the VPN
  ale.aos8.aos8_spb_ipvpn:
    config:
      - isid: 10500
        address_families:
          - afi: ipv4
            binds:
              - vrf: USERS
                gateway: 198.51.100.1
    state: merged
```

### Announcing the routes of the fabric to a router

These tasks go on with the leaf of the last example. A campus router is on port 1/1/3. It gets only the networks of the prefix list, with OSPF. The names must exist before they are used, so the order is: prefix list, route map, import, redistribution. To remove them, use the opposite order.

```yaml
---
- name: Create the VRF of the campus
  ale.aos8.aos8_vrf:
    config:
      - vrf_name: CAMPUS
    state: merged

- name: Create the interface to the campus router
  ale.aos8.aos8_l3_interfaces:
    config:
      - name: to-campus
        vrf: CAMPUS
        address: 198.51.100.129
        mask: 255.255.255.252
        type: rtr-port
        port_id: "4010"
        rtr_port:
          port: 1/1/3
    state: merged

- name: Select the networks that the campus can have
  ale.aos8.aos8_prefix_lists:
    config:
      - vrf: CAMPUS
        afi: ipv4
        prefix_lists:
          - name: USERS-NETWORKS
            entries:
              - prefix: 203.0.113.0/24
                action: permit
    state: merged

- name: Announce them with a metric
  ale.aos8.aos8_route_maps:
    config:
      - vrf: CAMPUS
        route_map: TO-CAMPUS
        entries:
          - sequence: 10
            action: permit
            match:
              ip:
                address:
                  prefix_lists:
                    - USERS-NETWORKS
            set:
              metric:
                value: 10
    state: merged

- name: Import the routes of the users in the VRF of the campus
  ale.aos8.aos8_vrf_address_family:
    config:
      - name: USERS
        address_families:
          - afi: ipv4
            export:
              to_all_vrfs: false
      - name: CAMPUS
        address_families:
          - afi: ipv4
            distance: 100
            import:
              - vrf: USERS
    state: merged

- name: Announce the selected ones with OSPF
  ale.aos8.aos8_ospfv2:
    config:
      vrfs:
        - vrf: CAMPUS
          admin_state: enable
          redistribute:
            - protocol: import
              route_map: TO-CAMPUS
          areas:
            - area_id: 0.0.0.0
              interfaces:
                - interface: to-campus
                  admin_state: enable
    state: merged
```

The collection also has modules that configure a single setting, such as `aos8_ip_bgp_neighbor_remote_as`. For new playbooks, use the modules that group the options of a protocol, such as `aos8_bgp_global`.

### See Also:

* [Ansible Using collections](https://docs.ansible.com/ansible/latest/user_guide/collections_using.html) for more details.

## Testing

Every example and every option in the module documentation is run against an OmniSwitch by the lab tests in `tests/integration`. A unit test (`tests/unit/test_documentation.py`) fails when the documentation and the lab tests drift apart.

Tests | Command
--- | ---
Sanity | `ansible-test sanity --docker default`
Unit | `ansible-test units --docker default`
Lab | `ansible-playbook -i tests/integration/inventory.yml tests/integration/lab.yml` (see [tests/integration/README.md](https://github.com/ale-nsa-team/ale.aos8/blob/master/tests/integration/README.md))

## Contributing to this collection

We welcome community contributions to this collection. If you find problems, please open an issue or create a PR against the [Alcatel-Lucent Enterprise AOS 8 collection repository](https://github.com/ale-nsa-team/ale.aos8).

After changing the documentation of a module, run `python tools/build_docs.py` to rebuild `docs/` and the content table above, and add the matching task to `tests/integration`.

## Release notes

Release notes are available [here](https://github.com/ale-nsa-team/ale.aos8/blob/master/CHANGELOG.rst).

## More information

- [Ansible network resources](https://docs.ansible.com/ansible/latest/network/getting_started/network_resources.html)
- [Ansible Collection overview](https://github.com/ansible-collections/overview)
- [Ansible User guide](https://docs.ansible.com/ansible/latest/user_guide/index.html)
- [Ansible Developer guide](https://docs.ansible.com/ansible/latest/dev_guide/index.html)

## Licensing

GNU General Public License v3.0 or later.

See [LICENSE](https://www.gnu.org/licenses/gpl-3.0.txt) to see the full text.
