==================================
ALE AOS8 Collection Release Notes
==================================

.. contents:: Topics

v1.2.0
======

Release Summary
---------------

This release adds the modules for an EVPN-VXLAN fabric: VRFs, IP interfaces,
OSPF, BFD, BGP, link aggregates, services and anycast gateways. It also adds the
modules for a Shortest Path Bridging (SPB) fabric: the backbone, its interfaces,
the services and the layer 3 VPNs. Other new modules are for VRRP, route maps,
ports, LLDP, the switch log and IGMP snooping. They are validated against
AOS 8.11.162.R01 and AOS 8.11.69.R02.

The 20 main modules group the options of one protocol, as the resource modules of
the other network collections do. 65 more modules configure one setting or
feature each, or read information from the switch. The modules that configure
the switch have the states, check mode and ``--diff`` of the resource modules of
this collection.

Major Changes
-------------

- Added the main modules ``aos8_bgp_global``, ``aos8_bgp_address_family``,
  ``aos8_ospf_interfaces``, ``aos8_bfd_global``, ``aos8_bfd_interfaces``,
  ``aos8_lag_interfaces``, ``aos8_lacp_interfaces``,
  ``aos8_vrf_address_family``, ``aos8_evpn_global``, ``aos8_prefix_lists``,
  ``aos8_route_maps``, ``aos8_interfaces``, ``aos8_lldp_global``,
  ``aos8_logging_global``, ``aos8_igmp_snooping``, ``aos8_vrrp_interfaces``,
  ``aos8_spb_global``, ``aos8_spb_interfaces``, ``aos8_service_spb`` and
  ``aos8_spb_ipvpn``. Use them for new playbooks.
- Added 65 modules for one setting or feature each, such as
  ``aos8_ip_bgp_neighbor_remote_as``.

Minor Changes
-------------

- aos8_facts - added the new resources to ``gather_network_resources``.
- aos8_hostname - added the ``deleted`` state, which takes the system name
  out of the configuration.
- aos8_l3_interfaces - added the ``service`` and ``rtr-port`` types, and the
  ``rtr_port``, ``anycast_gateway_address``, ``local_proxy_arp`` and
  ``admin_state`` options. The facts now say which service or port an interface
  is bound to.
- aos8_ospfv2 - added the ``type``, ``summary`` and ``default_metric`` options of
  an area, and the ``router_id``, ``redistribute``, ``bfd``, ``timers`` and
  ``vrfs`` options. ``deleted`` without ``config`` also puts BFD and the timers of
  the default VRF back to their default value, and removes the redistribution.
- aos8_static_routes - added the ``vrf`` option.
- aos8_vlans - added the ``spanning_tree`` option.
- Resource modules - a command that the switch refuses is now named in the error
  message, with the answer of the switch.
- terminal - an answer that starts with ``WARNING:`` is now a warning of the
  task and no longer a failure, because AOS applies the command.

Bugfixes
--------

- aos8_bgp - the ``remote_as`` of a neighbor that has the default value, and an
  autonomous system number written as ``1.10``, are now idempotent.

New Modules
-----------

Main modules

- aos8_bgp_global - Resource module to configure BGP and its neighbors.
- aos8_bgp_address_family - Resource module to configure the address families of BGP.
- aos8_ospf_interfaces - Resource module to configure OSPF interfaces.
- aos8_bfd_global - Resource module to configure BFD on the switch.
- aos8_bfd_interfaces - Resource module to configure BFD interfaces.
- aos8_lag_interfaces - Resource module to configure link aggregates and their ports.
- aos8_lacp_interfaces - Resource module to configure the LACP options of ports.
- aos8_vrf_address_family - Resource module to configure the import and export of routes of a VRF.
- aos8_evpn_global - Resource module to configure the place of a switch in an EVPN fabric.
- aos8_prefix_lists - Resource module to configure the prefix lists used to select routes.
- aos8_route_maps - Resource module to configure route maps.
- aos8_interfaces - Resource module to configure the settings of ports.
- aos8_lldp_global - Resource module to configure LLDP on the switch.
- aos8_logging_global - Resource module to configure the switch log.
- aos8_igmp_snooping - Resource module to configure IGMP snooping.
- aos8_vrrp_interfaces - Resource module to configure the VRRP virtual routers of IP interfaces.
- aos8_spb_global - Resource module to configure the SPB backbone.
- aos8_spb_interfaces - Resource module to configure the SPB interfaces.
- aos8_service_spb - Resource module to configure SPB services.
- aos8_spb_ipvpn - Resource module to configure the L3 VPNs of SPB.

Modules for one setting or feature

- aos8_config_backup - Read what describes a configuration backup.
- aos8_image_info - List the AOS image files of a switch.
- aos8_ip_anycast_gateway_mac - Resource module to configure the MAC address of the anycast gateways.
- aos8_ip_bfd_admin_state - Resource module to enable or disable BFD in a VRF.
- aos8_ip_bfd_echo_interval - Resource module to configure the BFD minimum echo receive interval.
- aos8_ip_bfd_interface - Resource module to configure BFD interfaces.
- aos8_ip_bfd_interface_admin_state - Resource module to enable or disable BFD interfaces.
- aos8_ip_bfd_receive - Resource module to configure the BFD minimum receive interval.
- aos8_ip_bfd_transmit - Resource module to configure the BFD transmit interval.
- aos8_ip_bgp_address_family_evpn - Resource module to configure the BGP EVPN address family.
- aos8_ip_bgp_admin_state - Resource module to configure the administrative state of BGP.
- aos8_ip_bgp_autonomous_system - Resource module to configure the BGP autonomous system number.
- aos8_ip_bgp_bfd_state - Resource module to configure the BFD state of BGP.
- aos8_ip_bgp_client_to_client_reflection - Resource module to configure the BGP route reflection.
- aos8_ip_bgp_cluster_id - Resource module to configure the BGP cluster ID.
- aos8_ip_bgp_evpn_fabric_autonomous_system - Resource module to configure the EVPN fabric autonomous system number.
- aos8_ip_bgp_neighbor - Resource module to configure BGP neighbors.
- aos8_ip_bgp_neighbor_activate_evpn - Resource module to configure the EVPN capability of BGP neighbors.
- aos8_ip_bgp_neighbor_admin_state - Resource module to configure the administrative state of BGP neighbors.
- aos8_ip_bgp_neighbor_bfd_state - Resource module to configure the BFD state of BGP neighbors.
- aos8_ip_bgp_neighbor_ebgp_multihop - Resource module to configure the EBGP multihop of BGP neighbors.
- aos8_ip_bgp_neighbor_evpn_nbr_type_fabric - Resource module to configure the EVPN fabric neighbor type of BGP neighbors.
- aos8_ip_bgp_neighbor_remote_as - Resource module to configure the autonomous system number of BGP neighbors.
- aos8_ip_bgp_neighbor_route_reflector_client - Resource module to configure the route reflector client setting of BGP neighbors.
- aos8_ip_bgp_neighbor_ttl_security - Resource module to configure the TTL security of BGP neighbors.
- aos8_ip_bgp_neighbor_update_source - Resource module to configure the update source of BGP neighbors.
- aos8_ip_export - Resource module to configure the export of routes.
- aos8_ip_import - Resource module to configure the import of routes.
- aos8_ip_interface - Resource module to configure IP interfaces.
- aos8_ip_interface_anycast_gateway_address - Resource module to configure the anycast gateway address of IP interfaces.
- aos8_ip_interface_rtr_port - Resource module to configure router ports.
- aos8_ip_load_bgp - Resource module to load BGP.
- aos8_ip_load_ospf - Resource module to load OSPF.
- aos8_ip_ospf_admin_state - Resource module to enable or disable OSPF in a VRF.
- aos8_ip_ospf_area - Resource module to configure OSPF areas.
- aos8_ip_ospf_bfd_state - Resource module to enable or disable BFD for OSPF in a VRF.
- aos8_ip_ospf_interface - Resource module to configure OSPF interfaces.
- aos8_ip_ospf_interface_admin_state - Resource module to configure the administrative state of OSPF interfaces.
- aos8_ip_ospf_interface_area - Resource module to configure the area of OSPF interfaces.
- aos8_ip_ospf_interface_bfd_state - Resource module to configure the BFD state of OSPF interfaces.
- aos8_ip_ospf_interface_type - Resource module to configure the type of OSPF interfaces.
- aos8_ip_ospf_spf_timer - Resource module to configure the OSPF SPF timers.
- aos8_ip_pim_interface - Resource module to configure PIM interfaces.
- aos8_ip_router_router_id - Resource module to configure the router ID.
- aos8_ip_static_route - Resource module to configure IPv4 static routes.
- aos8_linkagg_lacp_agg_actor_admin_key - Resource module to configure the actor administrative key of LACP link aggregates.
- aos8_linkagg_lacp_agg_actor_system_id - Resource module to configure the actor system ID of LACP link aggregates.
- aos8_linkagg_lacp_agg_size - Resource module to configure LACP link aggregates.
- aos8_linkagg_lacp_port_actor_admin_key - Resource module to configure LACP ports.
- aos8_linkagg_lacp_port_actor_system_id - Resource module to configure the actor system ID of LACP ports.
- aos8_linkagg_static_agg_size - Resource module to configure static link aggregates.
- aos8_linkagg_static_port_agg - Resource module to configure the ports of static link aggregates.
- aos8_lldp_neighbors - Read the LLDP neighbors of a switch.
- aos8_service_access - Resource module to configure service access ports.
- aos8_service_bgp_evpn - Resource module to configure the EVPN settings of a service.
- aos8_service_bgp_evpn_node_type - Resource module to configure the role of a switch in an EVPN fabric.
- aos8_service_bgp_evpn_route_target - Resource module to configure the route targets of an EVPN service.
- aos8_service_bgp_evpn_site_id_pod_id - Resource module to configure the site and the pod of a switch in an EVPN fabric.
- aos8_service_igmp_mld_proxy - Resource module to configure the IGMP and MLD proxy of an EVPN service.
- aos8_service_redist_source_vrf - Resource module to configure the routes that a fabric service announces.
- aos8_service_sap - Resource module to configure service access points.
- aos8_service_vpls - Resource module to configure VPLS services.
- aos8_service_vxlan - Resource module to configure VXLAN services.
- aos8_vlan_members_tagged - Resource module to configure the tagged members of VLANs.
- aos8_vrf - Resource module to configure VRF instances.

New Filters
-----------

- aos8_lldp_links - Builds the list of the links between switches from their
  LLDP neighbors.

v1.1.2
======

Release Summary
---------------

This patch release adds the ``content`` option to ``aos8_config``, the
recommended way to send a Jinja2 template rendered with the
``ansible.builtin.template`` lookup.

Minor Changes
-------------

- aos8_config - Add the ``content`` option for configuration text that is
  already rendered, for example with
  ``content: "{{ lookup('ansible.builtin.template', 'config.j2') }}"``
  (https://github.com/ale-nsa-team/ale.aos8/issues/12). Thanks to mksbv for the
  report.

Deprecated Features
-------------------

- aos8_config - Jinja2 templates given in ``src`` are processed by
  ``ansible.netcommon``, which deprecates this processing and stops it after
  January 2028. Use ``content`` with the ``ansible.builtin.template`` lookup
  instead.

v1.1.1
======

Release Summary
---------------

This patch release restores the behaviour of ``ansible_aos_flash_synchro_flag``.

Bugfixes
--------

- cliconf - ``ansible_aos_flash_synchro_flag`` now runs ``copy running certified
  flash-synchro``, the full form of the ``copy flash-synchro`` command used in
  1.0.2. In 1.1.0 it ran ``copy running certified`` without ``flash-synchro``.

v1.1.0
======

Release Summary
---------------

This release prepares the collection for Ansible Galaxy. Every module is now
documented, unit tested, and tested against an OmniSwitch running AOS
8.11.162.R01. The resource modules share one engine and are idempotent.

Major Changes
-------------

- All resource modules were rewritten on a shared engine. They now support the
  states ``merged``, ``replaced``, ``overridden``, ``deleted``, ``gathered``,
  ``rendered`` and ``parsed``, report ``changed`` only when the switch
  configuration differs, and honour check mode.
- Added unit tests, lab (integration) tests and a GitHub Actions workflow.
- Added documentation for every module, in the module and in ``docs/``.

Minor Changes
-------------

- aos8_facts - added the basic facts ``ansible_net_model``,
  ``ansible_net_version``, ``ansible_net_hostname`` and ``ansible_net_system``.
- aos8_facts - added the ``bgp``, ``ntp``, ``ospfv2`` and ``static_routes``
  resources to ``gather_network_resources``.
- aos8_l3_interfaces - interfaces in a VRF are now read from the switch.
- aos8_ntp - added the ``prefer``, ``burst``, ``iburst``, ``minpoll``,
  ``maxpoll`` and ``version`` options of a server.
- aos8_ospfv2 - added the ``gathered`` and ``deleted`` states.
- aos8_static_routes - added routes through an IP interface.
- terminal - every ``ERROR:`` answer of the switch now fails the task.

Breaking Changes / Porting Guide
--------------------------------

- aos8_bgp - removed the ``purged`` state, which had no AOS equivalent.
- aos8_command - removed the ``output`` option, which had no effect.
- aos8_config - removed the ``parents``, ``replace`` and ``defaults`` options,
  the ``strict`` and ``exact`` values of ``match``, the ``startup``,
  ``session`` and ``validate_config`` values of ``diff_against``. They came
  from another platform and did not work on AOS.
- aos8_facts - ``gather_subset`` now defaults to ``min``. The ``port_security``
  resource was removed because it had no module.
- aos8_hostname - removed the ``deleted`` state. It set the system name to
  ``changeme``.
- aos8_l3_interfaces - ``type`` only accepts ``vlan``. The ``rtr-port`` and
  ``tunnel`` values produced commands the switch rejected.
- aos8_ntp - removed the options that were accepted but ignored
  (``authenticate``, ``authentication_keys``, ``local_interface``,
  ``qos_dscp``, ``serve``, ``trusted_key`` and the per-server ``vrf``,
  ``source``, ``local_interface`` and ``key_id``).
- aos8_ospfv2 - removed the ``area`` option of an interface. The area is the
  one the interface is listed under.
- aos8_static_routes - removed the options that were accepted but ignored
  (``vrf``, ``nexthop_grp``, ``mpls_label``, ``track``).
- aos8_trap_managers - ``port`` now defaults to 162, the SNMP trap port,
  instead of 161.
- aos8_vlans - ``admin`` and ``mtu`` have no default any more, so ``merged``
  no longer resets them. ``replaced`` and ``overridden`` reset them to
  ``enable`` and 1500.

Bugfixes
--------

- cliconf - ``ansible_aos_flash_synchro_flag`` ran ``copy flash-synchro``, which
  AOS 8.11 does not support, and the task then failed with "Certified
  directory not synchronized". It now certifies with ``copy running
  certified``, after the configuration is saved.
- aos8_config - check mode no longer changes the switch.
- aos8_config - with ``backup_options``, the task reported ``changed=false``
  after changing the switch when the backup file already held the same
  content (``ansible.netcommon`` replaced the result of the module with the
  status of the backup file).
- aos8_config - ``save_when`` and ``--diff`` no longer fail.
- aos8_l2_interfaces - link aggregates are recognized in the output of the
  switch, so their VLAN membership is idempotent.
- aos8_ntp - the module no longer writes a ``whatInObjs.txt`` file.
- aos8_radius_servers, aos8_static_routes, aos8_trap_managers, aos8_ospfv2 -
  the modules no longer report ``changed`` at every run.
- aos8_radius_servers - the shared secret is no longer shown in the task
  output.
- All resource modules - the ``parsed`` state now returns the parsed data.
- Removed the broken ``hostname`` action plugin.
- Fix the ``SyntaxWarning: invalid escape sequence`` raised by Python 3.12 in
  the fact parsers (https://github.com/ale-nsa-team/ale.aos8/pull/6).
  Thanks to lukeod.
- Fix the ansible-core deprecation warnings about ``ansible.module_utils._text``,
  ``_collections_compat`` and ``warnings`` in ``exit_json``
  (https://github.com/ale-nsa-team/ale.aos8/issues/7). Thanks to mksbv for the report.

v1.0.2
======

Release Summary
---------------

This patch release adds the missing ``meta/runtime.yml`` so the aos8 action
plugin is invoked correctly. This fixes fact-module discovery for the
``ale.aos8.aos8`` network OS and ensures ``aos8_config`` sends file contents
when using the ``src`` option.

Bugfixes
--------

- collection - Add ``meta/runtime.yml`` with action plugin routing and
  action groups. Fixes "No fact modules available" for the ``ale.aos8.aos8``
  network OS and ensures the action plugin runs so ``aos8_config`` ``src``
  sends file contents instead of the filename
  (https://github.com/ale-nsa-team/ale.aos8/issues/1).

v1.0.1
======

Release Summary
---------------

This patch release fixes the radius-server fact parser, which failed to
return any facts due to an invalid regular expression.

Bugfixes
--------

- radius_servers - Close the unbalanced ``host`` named capture group in the
  radius-server fact parser. The group was never terminated, making the
  regular expression invalid and causing fact gathering to fail at runtime
  (https://github.com/ale-nsa-team/ale.aos8/issues/3).

v1.0.0
======

Release Summary
---------------

Initial release of the ale.aos8 collection.
