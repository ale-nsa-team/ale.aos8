.. _ale.aos8.aos8_service_bgp_evpn_module:

ale.aos8.aos8_service_bgp_evpn
******************************

**Resource module to configure the EVPN settings of a service**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the settings that belong to BGP EVPN of VXLAN services on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of EVPN services.
   * - – ``bgp_evpn``
     - str
     - ``enable``, ``disable``
     - BGP EVPN. It cannot be disabled once it is enabled.
   * - – ``bridge_type``
     - str
     - ``vlan-based``, ``enhanced-vlan-bundle``
     - How the VLANs map to the service. ``vlan-based`` is one VLAN for one service. The default value is ``enhanced-vlan-bundle``. It is not possible for a service with ``config[].vpn_type=fabric-vpn``. AOS refuses this change while the service is enabled. The module disables the service, makes the change and enables it again.
   * - – ``broadcast``
     - str
     - ``enable``, ``disable``
     - Floods the broadcast traffic. The default value is ``enable``.
   * - – ``igmp_mld_proxy``
     - str
     - ``enable``, ``disable``
     - Proxy for IGMP and MLD. The default value is ``disable``. Its options are in ``ale.aos8.aos8_service_igmp_mld_proxy``.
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
   * - – ``service_id``
     - int / **required**
     -
     - Number of the service.
   * - – ``unknown_multicast``
     - str
     - ``enable``, ``disable``
     - Floods the unknown multicast traffic. The default value is ``enable``, and AOS does not support ``disable``.
   * - – ``unknown_unicast``
     - str
     - ``enable``, ``disable``
     - Floods the unknown unicast traffic. The default value is ``disable``.
   * - – ``vpn_type``
     - str
     - ``site-meta-vpn``, ``fabric-vpn``, ``default``
     - ``fabric-vpn`` is a service for symmetric routing, and ``site-meta-vpn`` one that connects sites. The default value is ``default``.
   * - – ``vrf``
     - str
     -
     - Name of the VRF of the service. The module reads it from the switch, so it is only checked.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot svcmgr`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given service match the task exactly. The options that are left out go back to their default value, except ``config[].bgp_evpn``. ``overridden`` does the same, and puts the other EVPN services back to the default values, in every VRF. ``deleted`` puts the options of the given services back to their default value. Without ``config``, this is done for every EVPN service. BGP EVPN stays enabled. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_service_vxlan``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The service must exist. ``ale.aos8.aos8_service_vxlan`` creates it.
- ``ale.aos8.aos8_service_redist_source_vrf`` manages the same entries as ``config[].redist_source_vrf``. Use one or the other for a service.
- The service needs an IP interface before a source VRF is removed or gets another route map. The module gives a warning when the switch keeps an entry.
- ``ale.aos8.aos8_service_igmp_mld_proxy`` and ``ale.aos8.aos8_service_bgp_evpn_route_target`` manage the other EVPN settings of a service.

Examples
--------

.. code-block:: yaml

    - name: Make a service VLAN based (the service is disabled during the change)
      ale.aos8.aos8_service_bgp_evpn:
        config:
          - service_id: 1300
            vrf: RED
            bridge_type: vlan-based
            broadcast: disable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 admin-state disable
    # vrf RED service 1300 bridge-type vlan-based
    # vrf RED service 1300 bgp-evpn broadcast disable
    # vrf RED service 1300 admin-state enable

    - name: Make a service a fabric service with multicast routing
      ale.aos8.aos8_service_bgp_evpn:
        config:
          - service_id: 1301
            bgp_evpn: enable
            vpn_type: fabric-vpn
            oism: enable
            igmp_mld_proxy: enable
            unknown_multicast: enable
            redist_source_vrf:
              - vrf_name: BLUE
              - vrf_name: RED
                route_map: R1
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1301 vpn-type fabric-vpn
    # vrf RED service 1301 oism enable
    # vrf RED service 1301 igmp-mld-proxy enable
    # vrf RED service 1301 redist source-vrf BLUE all-routes
    # vrf RED service 1301 redist source-vrf RED route-map R1

    - name: Give an existing service and a new setting in the same list
      ale.aos8.aos8_service_bgp_evpn:
        config:
          - service_id: 1300
            bridge_type: vlan-based
          - service_id: 1301
            unknown_unicast: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1301 bgp-evpn unknown-unicast enable

    - name: Filter the announced routes with a route map (the entry is created again)
      ale.aos8.aos8_service_bgp_evpn:
        config:
          - service_id: 1301
            redist_source_vrf:
              - vrf_name: BLUE
                route_map: R1
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED no service 1301 redist source-vrf BLUE
    # vrf RED service 1301 redist source-vrf BLUE route-map R1

    - name: Flood the ARP requests of a service
      ale.aos8.aos8_service_bgp_evpn:
        config:
          - service_id: 1300
            vrf: RED
            proxy_arp:
              arp_suppression: disable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 proxy-arp arp-suppression disable

    - name: Change the other options of proxy ARP
      ale.aos8.aos8_service_bgp_evpn:
        config:
          - service_id: 1300
            proxy_arp:
              arp_suppression: disable
              arp_probe: disable
              arp_unknown_options: reply
              unicast_forward: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 proxy-arp arp-probe disable
    # vrf RED service 1300 proxy-arp arp-unknown-options reply
    # vrf RED service 1300 proxy-arp arp-unknown-options unicast-forward enable

    - name: Put options of proxy ARP back to their default value
      ale.aos8.aos8_service_bgp_evpn:
        config:
          - service_id: 1300
            proxy_arp:
              arp_suppression: complete
              arp_probe: enable
              arp_unknown_options: forward
              unicast_forward: disable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 proxy-arp arp-suppression complete
    # vrf RED service 1300 proxy-arp arp-probe enable
    # vrf RED service 1300 proxy-arp arp-unknown-options forward
    # vrf RED service 1300 proxy-arp arp-unknown-options unicast-forward disable

    - name: Read the EVPN services from the switch
      ale.aos8.aos8_service_bgp_evpn:
        state: gathered

    - name: Make a service match the task exactly (the options left out go back to their default value)
      ale.aos8.aos8_service_bgp_evpn:
        config:
          - service_id: 1300
            broadcast: disable
          - service_id: 1301
            vpn_type: default
            oism: disable
            igmp_mld_proxy: disable
            unknown_unicast: disable
            broadcast: enable
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 admin-state disable
    # vrf RED service 1300 bridge-type enhanced-vlan-bundle
    # vrf RED service 1300 admin-state enable
    # vrf RED no service 1301 redist source-vrf RED
    # vrf RED no service 1301 redist source-vrf BLUE
    # vrf RED service 1301 oism disable
    # vrf RED service 1301 vpn-type default
    # vrf RED service 1301 bgp-evpn unknown-unicast disable
    # vrf RED service 1301 igmp-mld-proxy disable

    - name: Keep the settings of one service (the others go back to their default value)
      ale.aos8.aos8_service_bgp_evpn:
        config:
          - service_id: 1301
            broadcast: disable
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # vrf RED service 1300 bgp-evpn broadcast enable
    # vrf RED service 1301 bgp-evpn broadcast disable

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_service_bgp_evpn:
        config:
          - service_id: 100
            vrf: BLUE
            bridge_type: vlan-based
          - service_id: 101
            vrf: BLUE
            vpn_type: site-meta-vpn
            unknown_multicast: disable
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf BLUE service 100 bridge-type vlan-based
    # - vrf BLUE service 101 vpn-type site-meta-vpn
    # - vrf BLUE service 101 bgp-evpn unknown-multicast disable

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_service_bgp_evpn:
        running_config: "vrf RED service 110 vxlan vnid 1100 bgp-evpn enable bridge-type vlan-based vlan-xlation\
          \ enable\nvrf RED service 110 igmp-mld-proxy enable \n"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - service_id: 110
    #   vrf: RED
    #   bgp_evpn: enable
    #   bridge_type: vlan-based
    #   igmp_mld_proxy: enable

    - name: Put the settings of a service back to their default value
      ale.aos8.aos8_service_bgp_evpn:
        config:
          - service_id: 1301
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1301 bgp-evpn broadcast enable

    - name: Put the settings of every service back to their default value
      ale.aos8.aos8_service_bgp_evpn:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 bgp-evpn unknown-unicast disable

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["vrf RED service 1300 admin-state disable", "vrf RED service 1300 bridge-type vlan-based", "vrf RED service 1300 bgp-evpn broadcast disable", "vrf RED service 1300 admin-state enable"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"bgp_evpn": "enable", "bridge_type": "vlan-based", "igmp_mld_proxy": "enable", "service_id": 110, "vrf": "RED"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf BLUE service 100 bridge-type vlan-based", "vrf BLUE service 101 vpn-type site-meta-vpn", "vrf BLUE service 101 bgp-evpn unknown-multicast disable"]``

Authors
-------

- Samuel Yip Kah Yean (@samuelyip74)
- Mathias Guillemot (@mathias-gt)
