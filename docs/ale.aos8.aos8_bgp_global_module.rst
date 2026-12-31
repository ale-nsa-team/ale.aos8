.. _ale.aos8.aos8_bgp_global_module:

ale.aos8.aos8_bgp_global
************************

**Resource module to configure BGP and its neighbors**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages BGP on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8: the settings of the switch and the neighbors, in the default VRF and in other VRFs.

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
     - dict
     -
     - The configuration of BGP.
   * - – ``admin_state``
     - str
     - ``enable``, ``disable``
     - Administrative state of BGP. The default value is ``disable``.
   * - – ``as_number``
     - str
     -
     - Autonomous system number of the switch, as in ``65001``, or in the dotted form, as in ``1.10``. The default value of AOS is ``1``. With ``state=replaced`` and ``state=overridden``, it does not change when it is left out.
   * - – ``bfd``
     - bool
     -
     - BFD for BGP. It must also be enabled on the switch.
   * - – ``client_to_client_reflection``
     - bool
     -
     - Makes the switch a route reflector.
   * - – ``cluster_id``
     - str
     -
     - Cluster ID of the route reflector, written as an IPv4 address.
   * - – ``evpn_fabric_as_number``
     - str
     -
     - Autonomous system number of the EVPN fabric.
   * - – ``evpn_interop_vtep_discovery``
     - bool
     -
     - Finds the tunnel endpoints of the other switches from their MAC/IP and IP prefix routes, for an EVPN fabric with switches of other vendors. It is supported with AOS 8.11.69.R02.
   * - – ``neighbors``
     - list / elements=dict
     -
     - The BGP neighbors.
   * - – – ``admin_state``
     - str
     - ``enable``, ``disable``
     - Administrative state of the neighbor. The default value is ``disable``.
   * - – – ``bfd``
     - bool
     -
     - BFD for the neighbor. BFD must also be enabled with ``config.bfd`` and on the switch.
   * - – – ``ebgp_multihop``
     - int
     -
     - Highest number of hops to the neighbor, from 1 to 255. Mutually exclusive with ``config.neighbors[].ttl_security``.
   * - – – ``neighbor_address``
     - str / **required**
     -
     - IPv4 address of the neighbor.
   * - – – ``peer_type``
     - str
     - ``fabric``, ``default``
     - ``fabric`` says that the neighbor is in the EVPN fabric. The default value is ``default``. The EVPN address family must be enabled first, see ``ale.aos8.aos8_bgp_address_family``.
   * - – – ``remote_as``
     - str
     -
     - Autonomous system number of the neighbor, as in ``65001``, or in the dotted form, as in ``1.10``. The default value is ``1``.
   * - – – ``route_reflector_client``
     - bool
     -
     - Makes the neighbor a client of the route reflector.
   * - – – ``timers``
     - dict
     -
     - Timers of the session. The new values apply when the session restarts, which the module does not do.
   * - – – – ``holdtime``
     - int / **required**
     -
     - Time without a message after which the session is closed, in seconds, 0 or from 3 to 65535, and at least three times ``config.neighbors[].timers.keepalive``. The default value is 90.
   * - – – – ``keepalive``
     - int / **required**
     -
     - Time between two keepalive messages, in seconds, from 0 to 21845. The default value is 30.
   * - – – ``ttl_security``
     - int
     -
     - Highest number of hops between the switch and the neighbor, from 0 to 255. It must be set on both sides of the session.
   * - – – ``update_source``
     - str
     -
     - Name of the IP interface whose address is the source of the session. AOS chooses the interface when it is left out. Give the name and not the address, which AOS replaces by the name.
   * - – ``router_id``
     - str
     -
     - Router ID, written as an IPv4 address. AOS has one router ID in each VRF, for OSPF and BGP. It does not change when it is left out. AOS has no command to remove it, so ``state=deleted`` keeps it.
   * - – ``vrfs``
     - list / elements=dict
     -
     - The configuration of BGP in other VRFs.
   * - – – ``admin_state``
     - str
     - ``enable``, ``disable``
     - Administrative state of BGP. The default value is ``disable``.
   * - – – ``as_number``
     - str
     -
     - Autonomous system number of the switch, as in ``65001``, or in the dotted form, as in ``1.10``. The default value of AOS is ``1``. With ``state=replaced`` and ``state=overridden``, it does not change when it is left out.
   * - – – ``bfd``
     - bool
     -
     - BFD for BGP. It must also be enabled on the switch.
   * - – – ``client_to_client_reflection``
     - bool
     -
     - Makes the switch a route reflector.
   * - – – ``cluster_id``
     - str
     -
     - Cluster ID of the route reflector, written as an IPv4 address.
   * - – – ``evpn_fabric_as_number``
     - str
     -
     - Autonomous system number of the EVPN fabric.
   * - – – ``evpn_interop_vtep_discovery``
     - bool
     -
     - Finds the tunnel endpoints of the other switches from their MAC/IP and IP prefix routes, for an EVPN fabric with switches of other vendors. It is supported with AOS 8.11.69.R02.
   * - – – ``neighbors``
     - list / elements=dict
     -
     - The BGP neighbors.
   * - – – – ``admin_state``
     - str
     - ``enable``, ``disable``
     - Administrative state of the neighbor. The default value is ``disable``.
   * - – – – ``bfd``
     - bool
     -
     - BFD for the neighbor. BFD must also be enabled with ``config.vrfs[].bfd`` and on the switch.
   * - – – – ``ebgp_multihop``
     - int
     -
     - Highest number of hops to the neighbor, from 1 to 255. Mutually exclusive with ``config.vrfs[].neighbors[].ttl_security``.
   * - – – – ``neighbor_address``
     - str / **required**
     -
     - IPv4 address of the neighbor.
   * - – – – ``peer_type``
     - str
     - ``fabric``, ``default``
     - ``fabric`` says that the neighbor is in the EVPN fabric. The default value is ``default``. The EVPN address family must be enabled first, see ``ale.aos8.aos8_bgp_address_family``.
   * - – – – ``remote_as``
     - str
     -
     - Autonomous system number of the neighbor, as in ``65001``, or in the dotted form, as in ``1.10``. The default value is ``1``.
   * - – – – ``route_reflector_client``
     - bool
     -
     - Makes the neighbor a client of the route reflector.
   * - – – – ``timers``
     - dict
     -
     - Timers of the session. The new values apply when the session restarts, which the module does not do.
   * - – – – – ``holdtime``
     - int / **required**
     -
     - Time without a message after which the session is closed, in seconds, 0 or from 3 to 65535, and at least three times ``config.vrfs[].neighbors[].timers.keepalive``. The default value is 90.
   * - – – – – ``keepalive``
     - int / **required**
     -
     - Time between two keepalive messages, in seconds, from 0 to 21845. The default value is 30.
   * - – – – ``ttl_security``
     - int
     -
     - Highest number of hops between the switch and the neighbor, from 0 to 255. It must be set on both sides of the session.
   * - – – – ``update_source``
     - str
     -
     - Name of the IP interface whose address is the source of the session. AOS chooses the interface when it is left out. Give the name and not the address, which AOS replaces by the name.
   * - – – ``router_id``
     - str
     -
     - Router ID, written as an IPv4 address. AOS has one router ID in each VRF, for OSPF and BGP. It does not change when it is left out. AOS has no command to remove it, so ``state=deleted`` keeps it.
   * - – – ``vrf``
     - str / **required**
     -
     - Name of the VRF.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot bgp`` from the switch, and of ``show configuration snapshot ip-routing`` for ``config.router_id``.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes BGP match the task exactly, in the VRFs of the task. Options that are left out go back to their default value, and neighbors that are not in the task are removed. ``overridden`` does the same, and removes the configuration of BGP from the VRFs that are not in the task. ``deleted`` disables BGP, removes the neighbors, and puts every option back to its default value, in every VRF. With ``config``, only the given neighbors are removed, and the whole configuration of a VRF of ``config.vrfs`` that is given alone. ``gathered`` reads the configuration of every VRF from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The module loads BGP when it is not loaded.
- ``ale.aos8.aos8_bgp_address_family`` enables the EVPN address family and activates it for the neighbors.
- AOS changes the autonomous system number, the route reflection, the cluster ID and ``config.evpn_interop_vtep_discovery`` only while BGP is disabled. The module does not stop the sessions by itself: give ``config.admin_state=disable`` with the change, then enable BGP again.
- AOS restarts the session of a neighbor when its autonomous system number, its update source or its EBGP multihop changes.

Examples
--------

.. code-block:: yaml

    - name: Configure BGP and its neighbors
      ale.aos8.aos8_bgp_global:
        config:
          as_number: '65001'
          admin_state: enable
          neighbors:
            - neighbor_address: 10.10.10.21
              remote_as: '65021'
              update_source: Loopback0
              ebgp_multihop: 5
              bfd: true
              admin_state: enable
            - neighbor_address: 10.10.10.22
              remote_as: '65001'
              ttl_security: 2
              peer_type: fabric
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp autonomous-system 65001
    # ip bgp neighbor 10.10.10.21
    # ip bgp neighbor 10.10.10.21 remote-as 65021
    # ip bgp neighbor 10.10.10.21 update-source "Loopback0"
    # ip bgp neighbor 10.10.10.21 ebgp-multihop 5
    # ip bgp neighbor 10.10.10.21 bfd-state enable
    # ip bgp neighbor 10.10.10.21 admin-state enable
    # ip bgp neighbor 10.10.10.22
    # ip bgp neighbor 10.10.10.22 remote-as 65001
    # ip bgp neighbor 10.10.10.22 evpn-nbr-type-fabric
    # ip bgp neighbor 10.10.10.22 ttl-security 2
    # ip bgp admin-state enable

    - name: Change one neighbor and add another one
      ale.aos8.aos8_bgp_global:
        config:
          neighbors:
            - neighbor_address: 10.10.10.21
              ebgp_multihop: 6
              timers:
                keepalive: 3
                holdtime: 9
            - neighbor_address: 10.10.10.23
              remote_as: '1.10'
              peer_type: default
              admin_state: disable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp neighbor 10.10.10.21 ebgp-multihop 6
    # ip bgp neighbor 10.10.10.21 timers 3 9
    # ip bgp neighbor 10.10.10.23
    # ip bgp neighbor 10.10.10.23 remote-as 65546

    - name: Make the switch a route reflector (BGP is disabled for the change)
      ale.aos8.aos8_bgp_global:
        config:
          admin_state: disable
          client_to_client_reflection: true
          cluster_id: 1.1.1.1
          evpn_fabric_as_number: '1000'
          bfd: true
          neighbors:
            - neighbor_address: 10.10.10.22
              route_reflector_client: true
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp admin-state disable
    # ip bgp evpn-fabric-autonomous-system 1000
    # ip bgp client-to-client reflection
    # ip bgp cluster-id 1.1.1.1
    # ip bgp bfd-state enable
    # ip bgp neighbor 10.10.10.22 route-reflector-client

    - name: Find the tunnel endpoints of switches of other vendors
      ale.aos8.aos8_bgp_global:
        config:
          evpn_interop_vtep_discovery: true
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp evpn interop remote-vtep-discovery mac-ip-prefix-routes enable

    - name: Configure BGP in a VRF
      ale.aos8.aos8_bgp_global:
        config:
          vrfs:
            - vrf: RED
              as_number: '65099'
              admin_state: enable
              neighbors:
                - neighbor_address: 10.33.0.2
                  remote_as: '65098'
                  admin_state: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip load bgp
    # vrf RED ip bgp autonomous-system 65099
    # vrf RED ip bgp neighbor 10.33.0.2
    # vrf RED ip bgp neighbor 10.33.0.2 remote-as 65098
    # vrf RED ip bgp neighbor 10.33.0.2 admin-state enable
    # vrf RED ip bgp admin-state enable

    - name: Read the configuration of BGP from the switch
      ale.aos8.aos8_bgp_global:
        state: gathered

    - name: Set the router ID of a VRF
      ale.aos8.aos8_bgp_global:
        config:
          vrfs:
            - vrf: RED
              router_id: 10.33.0.1
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip router router-id 10.33.0.1

    - name: Make BGP match the task exactly in the default VRF
      ale.aos8.aos8_bgp_global:
        config:
          as_number: '65001'
          neighbors:
            - neighbor_address: 10.10.10.21
              remote_as: '65021'
              bfd: false
              admin_state: enable
        state: replaced

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip bgp neighbor 10.10.10.22
    # no ip bgp neighbor 10.10.10.23
    # ip bgp cluster-id 0.0.0.0
    # no ip bgp client-to-client reflection
    # no ip bgp evpn-fabric-autonomous-system
    # ip bgp bfd-state disable
    # no ip bgp neighbor 10.10.10.21 ebgp-multihop
    # ip bgp neighbor 10.10.10.21 update-source
    # ip bgp neighbor 10.10.10.21 timers 30 90
    # ip bgp neighbor 10.10.10.21 bfd-state disable

    - name: Keep only this configuration of BGP, in every VRF
      ale.aos8.aos8_bgp_global:
        config:
          as_number: '65002'
          client_to_client_reflection: false
          neighbors:
            - neighbor_address: 10.10.10.21
              remote_as: '65021'
              admin_state: enable
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # ip bgp autonomous-system 65002
    # vrf RED no ip bgp neighbor 10.33.0.2
    # vrf RED ip bgp admin-state disable
    # vrf RED ip bgp autonomous-system 1

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_bgp_global:
        config:
          as_number: '65010'
          neighbors:
            - neighbor_address: 1.1.1.1
              remote_as: '65010'
              route_reflector_client: false
          vrfs:
            - vrf: BLUE
              evpn_fabric_as_number: '9'
              evpn_interop_vtep_discovery: true
              client_to_client_reflection: true
              cluster_id: 9.9.9.9
              bfd: true
              admin_state: disable
              neighbors:
                - neighbor_address: 2.2.2.2
                  peer_type: fabric
                  update_source: lo
                  route_reflector_client: true
                  ttl_security: 1
                  bfd: true
                  admin_state: disable
                - neighbor_address: 3.3.3.3
                  ebgp_multihop: 2
                  peer_type: default
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip load bgp
    # - vrf BLUE ip load bgp
    # - ip bgp autonomous-system 65010
    # - vrf BLUE ip bgp evpn-fabric-autonomous-system 9
    # - vrf BLUE ip bgp evpn interop remote-vtep-discovery mac-ip-prefix-routes enable
    # - vrf BLUE ip bgp client-to-client reflection
    # - vrf BLUE ip bgp cluster-id 9.9.9.9
    # - vrf BLUE ip bgp bfd-state enable
    # - ip bgp neighbor 1.1.1.1
    # - ip bgp neighbor 1.1.1.1 remote-as 65010
    # - vrf BLUE ip bgp neighbor 2.2.2.2
    # - vrf BLUE ip bgp neighbor 2.2.2.2 update-source "lo"
    # - vrf BLUE ip bgp neighbor 2.2.2.2 evpn-nbr-type-fabric
    # - vrf BLUE ip bgp neighbor 2.2.2.2 route-reflector-client
    # - vrf BLUE ip bgp neighbor 2.2.2.2 ttl-security 1
    # - vrf BLUE ip bgp neighbor 2.2.2.2 bfd-state enable
    # - vrf BLUE ip bgp neighbor 3.3.3.3
    # - vrf BLUE ip bgp neighbor 3.3.3.3 ebgp-multihop 2

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_bgp_global:
        running_config: |
          ip load bgp
          ip bgp autonomous-system 65001
          ip bgp neighbor 1.1.1.10
          ip bgp neighbor 1.1.1.10 remote-as 65001
          ip bgp neighbor 1.1.1.10 admin-state enable
          ip bgp admin-state enable
        state: parsed

    # Value returned as parsed
    # ------------------------
    # as_number: '65001'
    # admin_state: enable
    # neighbors:
    #   - neighbor_address: 1.1.1.10
    #     remote_as: '65001'
    #     admin_state: enable

    - name: Remove a neighbor
      ale.aos8.aos8_bgp_global:
        config:
          neighbors:
            - neighbor_address: 10.10.10.21
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip bgp neighbor 10.10.10.21

    - name: Remove the configuration of BGP from one VRF (the default VRF does not change)
      ale.aos8.aos8_bgp_global:
        config:
          vrfs:
            - vrf: RED
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip bgp autonomous-system 1

    - name: Remove the whole configuration of BGP
      ale.aos8.aos8_bgp_global:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # ip bgp admin-state disable
    # no ip bgp neighbor 10.10.10.22
    # ip bgp autonomous-system 1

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
     - dict
     - when the module changed the switch
     - The configuration found on the switch after the module ran.
   * - ``before``
     - dict
     - when ``state`` is ``merged`` or ``replaced`` or ``overridden`` or ``deleted``
     - The configuration found on the switch before the module ran.
   * - ``commands``
     - list
     - when ``state`` is ``merged`` or ``replaced`` or ``overridden`` or ``deleted``
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip bgp autonomous-system 65001", "ip bgp neighbor 10.10.10.21", "ip bgp neighbor 10.10.10.21 remote-as 65021", "ip bgp neighbor 10.10.10.21 update-source \"Loopback0\"", "ip bgp neighbor 10.10.10.21 ebgp-multihop 5", "ip bgp neighbor 10.10.10.21 bfd-state enable", "ip bgp neighbor 10.10.10.21 admin-state enable", "ip bgp neighbor 10.10.10.22", "ip bgp neighbor 10.10.10.22 remote-as 65001", "ip bgp neighbor 10.10.10.22 evpn-nbr-type-fabric", "ip bgp neighbor 10.10.10.22 ttl-security 2", "ip bgp admin-state enable"]``
   * - ``gathered``
     - dict
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - dict
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``{"admin_state": "enable", "as_number": "65001", "neighbors": [{"admin_state": "enable", "neighbor_address": "1.1.1.10", "remote_as": "65001"}]}``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["ip load bgp", "vrf BLUE ip load bgp", "ip bgp autonomous-system 65010", "vrf BLUE ip bgp evpn-fabric-autonomous-system 9", "vrf BLUE ip bgp evpn interop remote-vtep-discovery mac-ip-prefix-routes enable", "vrf BLUE ip bgp client-to-client reflection", "vrf BLUE ip bgp cluster-id 9.9.9.9", "vrf BLUE ip bgp bfd-state enable", "ip bgp neighbor 1.1.1.1", "ip bgp neighbor 1.1.1.1 remote-as 65010", "vrf BLUE ip bgp neighbor 2.2.2.2", "vrf BLUE ip bgp neighbor 2.2.2.2 update-source \"lo\"", "vrf BLUE ip bgp neighbor 2.2.2.2 evpn-nbr-type-fabric", "vrf BLUE ip bgp neighbor 2.2.2.2 route-reflector-client", "vrf BLUE ip bgp neighbor 2.2.2.2 ttl-security 1", "vrf BLUE ip bgp neighbor 2.2.2.2 bfd-state enable", "vrf BLUE ip bgp neighbor 3.3.3.3", "vrf BLUE ip bgp neighbor 3.3.3.3 ebgp-multihop 2"]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
