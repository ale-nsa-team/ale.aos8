.. _ale.aos8.aos8_service_vxlan_module:

ale.aos8.aos8_service_vxlan
***************************

**Resource module to configure VXLAN services**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module creates, changes and removes VXLAN services on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8, with or without BGP EVPN.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 22 14 20 44

   * - Parameter
     - Type
     - Choices / default
     - Comments
   * - ``config``
     - list / elements=dict
     -
     - A list of services.
   * - – ``admin_state``
     - str
     - ``enable``, ``disable``
     - Administrative state. The default value is ``enable``.
   * - – ``bgp_evpn``
     - str
     - ``enable``, ``disable``
     - Enables BGP EVPN. It cannot be disabled afterwards. With ``state=replaced`` and ``state=overridden``, it does not change when it is left out.
   * - – ``bridge_type``
     - str
     - ``vlan-based``, ``enhanced-vlan-bundle``
     - How the VLANs map to the service. ``vlan-based`` is one VLAN for one service. The default value is ``enhanced-vlan-bundle``. It is not possible for a service with ``config[].vpn_type=fabric-vpn``. AOS refuses this change while the service is enabled. The module disables the service, makes the change and enables it again.
   * - – ``broadcast``
     - str
     - ``enable``, ``disable``
     - Floods the broadcast traffic. The default value is ``enable``.
   * - – ``description``
     - str
     -
     - Description of the service.
   * - – ``igmp_mld_proxy``
     - dict
     -
     - Proxy for IGMP and MLD. The proxy is enabled when this option is given, unless ``config[].igmp_mld_proxy.enabled`` is ``false``.
   * - – – ``enabled``
     - bool
     - Default: ``true``
     - Enables the proxy.
   * - – – ``igmp_proxy``
     - str
     - ``enable``, ``disable``
     - Proxy for IGMP. The default value is ``enable``.
   * - – – ``mld_proxy``
     - str
     - ``enable``, ``disable``
     - Proxy for MLD. The default value is ``enable``.
   * - – – ``smet_capability``
     - str
     - ``enable``, ``disable``
     - Selective multicast routes. The default value is ``enable``.
   * - – – ``smet_on_multihome``
     - str
     - ``df``, ``all``
     - Which switches of an Ethernet segment announce the selective multicast routes: the designated forwarder, ``df``, or ``all``. The default value is ``df``.
   * - – ``multicast_mode``
     - str
     - ``tandem``, ``head-end``, ``hybrid``
     - How the service sends broadcast and multicast traffic. The default value is ``hybrid``. AOS refuses this change while the service is enabled. The module disables the service, makes the change and enables it again.
   * - – ``oism``
     - str
     - ``enable``, ``disable``
     - Optimized inter-subnet multicast. It needs ``config[].vpn_type=fabric-vpn``. The default value is ``disable``.
   * - – ``proxy_arp``
     - dict
     -
     - Proxy ARP of an EVPN service. AOS always enables it, and each option changes one part of it. It is supported on the OmniSwitch 6860N-U28 with AOS 8.11.162.R01, and on every OmniSwitch that supports EVPN with AOS 8.11.69.R02.
   * - – – ``arp_probe``
     - str
     - ``enable``, ``disable``
     - Sends a request to a host before its old ARP entry is removed. The default value is ``enable``.
   * - – – ``arp_suppression``
     - str
     - ``complete``, ``disable``
     - What the switch does with the ARP requests. ``complete`` answers them and floods nothing, and ``disable`` floods them in the service. The default value is ``complete``.
   * - – – ``arp_unknown_options``
     - str
     - ``reply``, ``forward``, ``discard``
     - What the switch does with the ARP requests that have unknown options. The default value is ``discard``.
   * - – – ``unicast_forward``
     - str
     - ``enable``, ``disable``
     - Forwards the ARP requests for a known address to the network as unicast. The default value is ``disable``.
   * - – ``redist_source_vrf``
     - list / elements=dict
     -
     - The VRFs whose routes the service announces. It needs ``config[].vpn_type=fabric-vpn``. With ``state=merged``, the ones already on the switch stay.
   * - – – ``route_map``
     - str
     -
     - Name of the route map that filters the routes. Every route is announced when it is left out. A service always announces the routes of its own VRF, so only an entry with a route map is shown for this VRF.
   * - – – ``vrf_name``
     - str / **required**
     -
     - Name of the source VRF. ``default`` is the default VRF.
   * - – ``remove_ingress_tag``
     - str
     - ``enable``, ``disable``
     - Removes the VLAN tag of the frames that enter the service. With ``state=replaced`` and ``state=overridden``, it does not change when it is left out, because its default value depends on the bridge type.
   * - – ``route_targets``
     - list / elements=dict
     -
     - The route targets. AOS makes one from the service when there is none. With ``state=merged``, the ones already on the switch stay. AOS refuses this change while the service is enabled. The module disables the service, makes the change and enables it again.
   * - – – ``direction``
     - str / **required**
     - ``both``, ``import``, ``export``
     - Use of the route target.
   * - – – ``value``
     - str / **required**
     -
     - The route target, for example ``65001:100`` or ``1.1.1.2:100``.
   * - – ``service_id``
     - int / **required**
     -
     - Number of the service, from 1 to 32767.
   * - – ``service_id_range_end``
     - int
     -
     - Last service number, to configure a range of services.
   * - – ``unknown_multicast``
     - str
     - ``enable``, ``disable``
     - Floods the unknown multicast traffic. The default value is ``enable``, and AOS does not support ``disable``.
   * - – ``unknown_unicast``
     - str
     - ``enable``, ``disable``
     - Floods the unknown unicast traffic. The default value is ``disable``.
   * - – ``vlan_xlation``
     - str
     - ``enable``, ``disable``
     - VLAN translation. AOS always enables it on a service with BGP EVPN. With ``state=replaced`` and ``state=overridden``, it does not change when it is left out.
   * - – ``vpn_type``
     - str
     - ``site-meta-vpn``, ``fabric-vpn``, ``default``
     - ``fabric-vpn`` is a service for symmetric routing, and ``site-meta-vpn`` one that connects sites. The default value is ``default``.
   * - – ``vrf_default``
     - bool
     -
     - Says that the service is in the default VRF, which is the case when ``config[].vrf_name`` is left out.
   * - – ``vrf_name``
     - str
     -
     - Name of the VRF. The default VRF is used when it is left out. For an existing service, the module reads it from the switch.
   * - – ``vxlan_id``
     - int
     -
     - VXLAN network identifier, from 1 to 16777215. It is needed, except with ``state=deleted``.
   * - – ``vxlan_id_dotted``
     - str
     -
     - VXLAN network identifier in dotted format, for example ``0.4.176`` for 1200.
   * - – ``vxlan_id_dotted_range_end``
     - str
     -
     - Last network identifier in dotted format.
   * - – ``vxlan_id_range_end``
     - int
     -
     - Last network identifier. The range must have as many numbers as the range of services.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot svcmgr`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given entry match the task exactly. Attributes that are left out go back to their default value. ``overridden`` makes the whole resource match the task. VXLAN services found on the switch that are not in the task are removed, in every VRF. Services of another type stay. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- In a VRF other than the default one, a service needs ``config[].bgp_evpn=enable``. In the default VRF, BGP EVPN is not possible.
- The number and the network identifier of a service cannot change. Remove the service first.
- AOS refuses to remove a service that has access points or IP interfaces.
- The options from ``config[].bridge_type`` to ``config[].redist_source_vrf`` are for a service with BGP EVPN.
- The route map of a source VRF must exist. ``ale.aos8.aos8_route_maps`` creates it.
- The service needs an IP interface before a source VRF is removed or gets another route map. The module gives a warning when the switch keeps an entry.

Examples
--------

.. code-block:: yaml

    - name: Create EVPN services in a VRF
      ale.aos8.aos8_service_vxlan:
        config:
          - service_id: 1300
            vxlan_id: 1300
            description: users floor 1
            vrf_name: RED
            bgp_evpn: enable
          - service_id: 1301
            vxlan_id: 1301
            vpn_type: fabric-vpn
            vrf_name: RED
            bgp_evpn: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 vxlan vnid 1300 bgp-evpn enable description "users floor 1" vlan-xlation enable
    # vrf RED service 1301 vxlan vnid 1301 bgp-evpn enable vlan-xlation enable vpn-type fabric-vpn

    - name: Create a range of services in the default VRF
      ale.aos8.aos8_service_vxlan:
        config:
          - service_id: 1310
            service_id_range_end: 1311
            vxlan_id: 1310
            vxlan_id_range_end: 1311
            vrf_default: true
            multicast_mode: head-end
            admin_state: disable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # service 1310 vxlan vnid 1310 multicast-mode head-end admin-state disable
    # service 1311 vxlan vnid 1311 multicast-mode head-end admin-state disable

    - name: Give existing services and a new one in the same list, with a dotted network identifier
      ale.aos8.aos8_service_vxlan:
        config:
          - service_id: 1300
            vxlan_id: 1300
            vrf_name: RED
            bgp_evpn: enable
          - service_id: 1312
            vxlan_id_dotted: 0.5.32
            vlan_xlation: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # service 1312 vxlan vnid 1312 vlan-xlation enable

    - name: Change several options of services
      ale.aos8.aos8_service_vxlan:
        config:
          - service_id: 1300
            vxlan_id: 1300
            description: users
            remove_ingress_tag: enable
          - service_id: 1310
            vxlan_id: 1310
            admin_state: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 description "users"
    # vrf RED service 1300 remove-ingress-tag enable
    # service 1310 admin-state enable

    - name: Change the multicast mode of an enabled service
      ale.aos8.aos8_service_vxlan:
        config:
          - service_id: 1300
            vxlan_id: 1300
            multicast_mode: tandem
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 admin-state disable
    # vrf RED service 1300 multicast-mode tandem
    # vrf RED service 1300 admin-state enable

    - name: Put options back to their default value
      ale.aos8.aos8_service_vxlan:
        config:
          - service_id: 1311
            vxlan_id: 1311
            bgp_evpn: disable
            multicast_mode: hybrid
            remove_ingress_tag: disable
            vlan_xlation: disable
            vpn_type: default
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # service 1311 multicast-mode hybrid

    - name: Create an EVPN service with its route targets and its flooding options
      ale.aos8.aos8_service_vxlan:
        config:
          - service_id: 1303
            vxlan_id: 1303
            bridge_type: vlan-based
            broadcast: disable
            unknown_multicast: enable
            route_targets:
              - direction: both
                value: 65001:1303
              - direction: import
                value: '65001:9'
              - direction: export
                value: '65001:8'
            igmp_mld_proxy:
              enabled: true
              igmp_proxy: enable
              mld_proxy: disable
              smet_capability: enable
              smet_on_multihome: all
            proxy_arp:
              arp_suppression: disable
              arp_unknown_options: discard
            vrf_name: RED
            bgp_evpn: enable
        state: merged

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # vrf RED service 1303 proxy-arp arp-suppression disable
    # vrf RED service 1303 vxlan vnid 1303 bgp-evpn enable vlan-xlation enable
    # vrf RED service 1303 bridge-type vlan-based
    # vrf RED service 1303 bgp-evpn broadcast disable
    # vrf RED service 1303 bgp-evpn route-target both 65001:1303

    - name: Announce the routes of a VRF from a fabric service, with multicast routing
      ale.aos8.aos8_service_vxlan:
        config:
          - service_id: 1301
            oism: enable
            redist_source_vrf:
              - vrf_name: BLUE
              - vrf_name: RED
                route_map: R1
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1301 oism enable
    # vrf RED service 1301 redist source-vrf BLUE all-routes
    # vrf RED service 1301 redist source-vrf RED route-map R1

    - name: Make an EVPN service match the task exactly
      ale.aos8.aos8_service_vxlan:
        config:
          - service_id: 1303
            vxlan_id: 1303
            bridge_type: enhanced-vlan-bundle
            broadcast: enable
            unknown_unicast: disable
            oism: disable
            route_targets:
              - direction: import
                value: '65001:9'
            vrf_name: RED
            bgp_evpn: enable
        state: replaced

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # vrf RED no service 1303 bgp-evpn route-target both 65001:1303
    # vrf RED service 1303 bridge-type enhanced-vlan-bundle
    # vrf RED service 1303 igmp-mld-proxy disable

    - name: Read the services from the switch
      ale.aos8.aos8_service_vxlan:
        state: gathered

    - name: Make a service match the task exactly (the options left out go back to their default value)
      ale.aos8.aos8_service_vxlan:
        config:
          - service_id: 1300
            vxlan_id: 1300
            vrf_name: RED
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 admin-state disable
    # vrf RED service 1300 multicast-mode hybrid
    # vrf RED no service 1300 description
    # vrf RED service 1300 admin-state enable

    - name: Keep only one service (every other VXLAN service is removed)
      ale.aos8.aos8_service_vxlan:
        config:
          - service_id: 1300
            vxlan_id: 1300
            vrf_name: RED
            bgp_evpn: enable
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # vrf RED no service 1301 redist source-vrf BLUE
    # vrf RED no service 1301
    # vrf RED no service 1303
    # no service 1310
    # no service 1311
    # no service 1312

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_service_vxlan:
        config:
          - service_id: 200
            vxlan_id_dotted: 0.7.208
            vxlan_id_dotted_range_end: 0.7.209
            service_id_range_end: 201
            vpn_type: site-meta-vpn
            unknown_unicast: enable
            igmp_mld_proxy:
              enabled: false
              igmp_proxy: disable
              mld_proxy: enable
              smet_capability: disable
              smet_on_multihome: df
            unknown_multicast: disable
            vrf_name: RED
            bgp_evpn: enable
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf RED service 200 vxlan vnid 2000 bgp-evpn enable vlan-xlation enable vpn-type site-meta-vpn
    # - vrf RED service 200 bgp-evpn unknown-unicast enable
    # - vrf RED service 200 bgp-evpn unknown-multicast disable
    # - vrf RED service 201 vxlan vnid 2001 bgp-evpn enable vlan-xlation enable vpn-type site-meta-vpn
    # - vrf RED service 201 bgp-evpn unknown-unicast enable
    # - vrf RED service 201 bgp-evpn unknown-multicast disable

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_service_vxlan:
        running_config: |
          vrf RED service 100 vxlan vnid 1000 bgp-evpn enable description "users" vlan-xlation enable
          service 130 vxlan vnid 1300 multicast-mode head-end admin-state disable
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - service_id: 100
    #   vxlan_id: 1000
    #   vrf_name: RED
    #   bgp_evpn: enable
    #   description: users
    #   vlan_xlation: enable
    #   admin_state: enable
    # - service_id: 130
    #   vxlan_id: 1300
    #   multicast_mode: head-end
    #   admin_state: disable

    - name: Remove a service
      ale.aos8.aos8_service_vxlan:
        config:
          - service_id: 1300
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED no service 1300

    - name: Remove every VXLAN service
      ale.aos8.aos8_service_vxlan:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no service 1310

Return values
-------------

.. list-table::
   :header-rows: 1
   :widths: 22 14 20 44

   * - Key
     - Type
     - Returned
     - Description
   * - ``after``
     - list
     - when the module changed the switch
     - The configuration found on the switch after the module ran.
   * - ``before``
     - list
     - when ``state`` is ``merged`` or ``replaced`` or ``overridden`` or ``deleted``
     - The configuration found on the switch before the module ran.
   * - ``commands``
     - list
     - when ``state`` is ``merged`` or ``replaced`` or ``overridden`` or ``deleted``
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["vrf RED service 1300 vxlan vnid 1300 bgp-evpn enable description \"users floor 1\" vlan-xlation enable", "vrf RED service 1301 vxlan vnid 1301 bgp-evpn enable vlan-xlation enable vpn-type fabric-vpn"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"admin_state": "enable", "bgp_evpn": "enable", "description": "users", "service_id": 100, "vlan_xlation": "enable", "vrf_name": "RED", "vxlan_id": 1000}, {"admin_state": "disable", "multicast_mode": "head-end", "service_id": 130, "vxlan_id": 1300}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf RED service 200 vxlan vnid 2000 bgp-evpn enable vlan-xlation enable vpn-type site-meta-vpn", "vrf RED service 200 bgp-evpn unknown-unicast enable", "vrf RED service 200 bgp-evpn unknown-multicast disable", "vrf RED service 201 vxlan vnid 2001 bgp-evpn enable vlan-xlation enable vpn-type site-meta-vpn", "vrf RED service 201 bgp-evpn unknown-unicast enable", "vrf RED service 201 bgp-evpn unknown-multicast disable"]``

Authors
-------

- Samuel Yip Kah Yean (@samuelyip74)
- Mathias Guillemot (@mathias-gt)
