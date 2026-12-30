.. _ale.aos8.aos8_spb_ipvpn_module:

ale.aos8.aos8_spb_ipvpn
***********************

**Resource module to configure the L3 VPNs of SPB**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module binds VRFs to SPB services, and redistributes routes between them, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of I-SIDs.
   * - – ``address_families``
     - list / elements=dict
     -
     - The address families of the L3 VPN.
   * - – – ``afi``
     - str
     - ``ipv4`` (default)
     - Address family.
   * - – – ``binds``
     - list / elements=dict
     -
     - The VRFs that exchange their routes with the I-SID.
   * - – – – ``gateway``
     - str / **required**
     -
     - Address of the switch in the network of the I-SID. The other switches send the traffic of the VPN to it.
   * - – – – ``route_map``
     - str
     -
     - Name of the route map that filters the routes, without a space. Every route is taken when it is left out.
   * - – – – ``vrf``
     - str / **required**
     -
     - Name of the VRF. ``default`` is the default VRF.
   * - – – ``redistribute``
     - list / elements=dict
     -
     - The other sources whose routes are sent to the I-SID. Each entry has either ``config[].address_families[].redistribute[].vrf`` or ``config[].address_families[].redistribute[].isid``. AOS refuses a VRF that is bound to the same I-SID.
   * - – – – ``isid``
     - int
     -
     - The source I-SID.
   * - – – – ``route_map``
     - str
     -
     - Name of the route map that filters the routes, without a space. Every route is taken when it is left out.
   * - – – – ``vrf``
     - str
     -
     - Name of the source VRF. ``default`` is the default VRF.
   * - – ``isid``
     - int / **required**
     -
     - The I-SID of the L3 VPN, from 256 to 16777214.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot spb-isis`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given I-SID match the task exactly. Its other binds and redistributions are removed. ``overridden`` does the same, and removes the binds and the redistributions of the I-SIDs that are not in the task. ``deleted`` removes the binds and the redistributions of the given I-SIDs. Without ``config``, this is done for every I-SID. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The VRF must exist. ``ale.aos8.aos8_vrf`` creates it. AOS removes its binds with it.
- A bind is active when the I-SID has a service on the switch, with an IP interface that has the address of the gateway in the VRF. Create them first with ``ale.aos8.aos8_service_spb`` and ``ale.aos8.aos8_l3_interfaces``. ``show spb ipvpn bind`` shows ``*`` in front of an active bind.
- The VRF also needs an export, to send its routes, and an import from the I-SID, to receive the routes of the other switches. ``ale.aos8.aos8_vrf_address_family`` manages them.
- AOS cannot change a bind or a redistribution. The module removes it and creates it again, which interrupts the traffic of the VPN.
- The route maps must exist in the default VRF. ``ale.aos8.aos8_route_maps`` creates them.

Examples
--------

.. code-block:: yaml

    - name: Bind a VRF to its I-SID
      ale.aos8.aos8_spb_ipvpn:
        config:
          - isid: 11500
            address_families:
              - afi: ipv4
                binds:
                  - vrf: RED
                    gateway: 198.51.100.1
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # spb ipvpn bind vrf RED isid 11500 gateway 198.51.100.1 all-routes

    - name: Add another L3 VPN that also sends the routes of other sources
      ale.aos8.aos8_spb_ipvpn:
        config:
          - isid: 11501
            address_families:
              - afi: ipv4
                binds:
                  - vrf: BLUE
                    gateway: 203.0.113.1
                    route_map: R1
                redistribute:
                  - vrf: RED
                  - isid: 11500
                    route_map: R1
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # spb ipvpn bind vrf BLUE isid 11501 gateway 203.0.113.1 import-route-map R1
    # spb ipvpn redist source-vrf RED destination-isid 11501 all-routes
    # spb ipvpn redist source-isid 11500 destination-isid 11501 route-map R1

    - name: Filter the routes of a bind (it is created again)
      ale.aos8.aos8_spb_ipvpn:
        config:
          - isid: 11500
            address_families:
              - afi: ipv4
                binds:
                  - vrf: RED
                    gateway: 198.51.100.1
                    route_map: R1
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # no spb ipvpn bind vrf RED isid 11500 gateway 198.51.100.1
    # spb ipvpn bind vrf RED isid 11500 gateway 198.51.100.1 import-route-map R1

    - name: Read the configuration from the switch
      ale.aos8.aos8_spb_ipvpn:
        state: gathered

    - name: Make an I-SID match the task exactly
      ale.aos8.aos8_spb_ipvpn:
        config:
          - isid: 11501
            address_families:
              - afi: ipv4
                binds:
                  - vrf: BLUE
                    gateway: 203.0.113.1
                redistribute:
                  - isid: 11500
                    route_map: R1
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # no spb ipvpn redist source-vrf RED destination-isid 11501
    # no spb ipvpn bind vrf BLUE isid 11501 gateway 203.0.113.1
    # spb ipvpn bind vrf BLUE isid 11501 gateway 203.0.113.1 all-routes

    - name: Keep only this L3 VPN
      ale.aos8.aos8_spb_ipvpn:
        config:
          - isid: 11501
            address_families:
              - afi: ipv4
                binds:
                  - vrf: RED
                    gateway: 198.51.100.1
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no spb ipvpn bind vrf RED isid 11500 gateway 198.51.100.1
    # spb ipvpn bind vrf RED isid 11501 gateway 198.51.100.1 all-routes

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_spb_ipvpn:
        config:
          - isid: 10500
            address_families:
              - afi: ipv4
                binds:
                  - vrf: USERS
                    gateway: 198.51.100.1
                redistribute:
                  - vrf: GUESTS
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - spb ipvpn bind vrf USERS isid 10500 gateway 198.51.100.1 all-routes
    # - spb ipvpn redist source-vrf GUESTS destination-isid 10500 all-routes

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_spb_ipvpn:
        running_config: |
          spb ipvpn bind vrf USERS isid 10500 gateway 198.51.100.1 import-route-map RM1
          spb ipvpn redist source-isid 10501 destination-isid 10500 all-routes
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - isid: 10500
    #   address_families:
    #     - afi: ipv4
    #       binds:
    #         - vrf: USERS
    #           gateway: 198.51.100.1
    #           route_map: RM1
    #       redistribute:
    #         - isid: 10501

    - name: Remove an L3 VPN
      ale.aos8.aos8_spb_ipvpn:
        config:
          - isid: 11501
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no spb ipvpn bind vrf RED isid 11501 gateway 198.51.100.1

    - name: Remove every L3 VPN
      ale.aos8.aos8_spb_ipvpn:
        state: deleted

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no spb ipvpn bind vrf RED isid 11500 gateway 198.51.100.1
    # no spb ipvpn redist source-vrf BLUE destination-isid 11500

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["spb ipvpn bind vrf RED isid 11500 gateway 198.51.100.1 all-routes"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"address_families": [{"afi": "ipv4", "binds": [{"gateway": "198.51.100.1", "route_map": "RM1", "vrf": "USERS"}], "redistribute": [{"isid": 10501}]}], "isid": 10500}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["spb ipvpn bind vrf USERS isid 10500 gateway 198.51.100.1 all-routes", "spb ipvpn redist source-vrf GUESTS destination-isid 10500 all-routes"]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
