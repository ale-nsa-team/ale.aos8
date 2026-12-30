.. _ale.aos8.aos8_vrf_address_family_module:

ale.aos8.aos8_vrf_address_family
********************************

**Resource module to configure the import and export of routes of a VRF**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the routes that a VRF exports to the other VRFs and imports from them, from EVPN instances and from SPB services, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of VRFs.
   * - – ``address_families``
     - list / elements=dict
     -
     - The address families of the VRF.
   * - – – ``afi``
     - str
     - ``ipv4`` (default)
     - Address family.
   * - – – ``distance``
     - int
     -
     - Preference of the imported routes, from 1 to 255. The route with the lowest preference is used. The default value is ``210``. It applies to every imported route of the VRF, and to no other route.
   * - – – ``export``
     - dict
     -
     - The routes that the VRF exports. A VRF has one export.
   * - – – – ``route_map``
     - str
     -
     - Name of the route map that filters the routes. Every route is taken when it is left out.
   * - – – – ``to_all_vrfs``
     - bool
     -
     - Exports the routes directly to every other VRF, without an import there.
   * - – – ``import``
     - list / elements=dict
     -
     - Where the VRF imports routes from. Each entry has one of ``config[].address_families[].import[].vrf``, ``config[].address_families[].import[].evi`` and ``config[].address_families[].import[].isid``.
   * - – – – ``evi``
     - int
     -
     - EVPN instance.
   * - – – – ``isid``
     - int
     -
     - SPB service.
   * - – – – ``route_map``
     - str
     -
     - Name of the route map that filters the routes. Every route is taken when it is left out.
   * - – – – ``vrf``
     - str
     -
     - Name of the source VRF. ``default`` is the default VRF.
   * - – ``name``
     - str / **required**
     -
     - Name of the VRF. ``default`` is the default VRF.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot ip-routing`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given VRF match the task exactly. Its other imports, and its export when it is left out, are removed. The distance goes back to its default value when it is left out. ``overridden`` does the same, and removes the imports and the exports of the VRFs that are not in the task. ``deleted`` removes the imports and the export of the given VRFs, and puts the distance back to its default value. Without ``config``, this is done for every VRF. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The VRF must exist. ``ale.aos8.aos8_vrf`` creates it.
- AOS cannot change an import or an export. The module removes it and creates it again.
- The route maps must exist, in the VRF that imports or exports the routes. ``ale.aos8.aos8_route_maps`` creates them.

Examples
--------

.. code-block:: yaml

    - name: Export the routes of a VRF and import them in another one
      ale.aos8.aos8_vrf_address_family:
        config:
          - name: RED
            address_families:
              - afi: ipv4
                export:
                  to_all_vrfs: false
          - name: BLUE
            address_families:
              - afi: ipv4
                import:
                  - vrf: RED
                  - evi: 5000
                    route_map: R1
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip export all-routes
    # vrf BLUE ip import vrf RED all-routes
    # vrf BLUE ip import evi 5000 route-map R1

    - name: Add imports to a VRF that has some
      ale.aos8.aos8_vrf_address_family:
        config:
          - name: BLUE
            address_families:
              - afi: ipv4
                import:
                  - vrf: RED
                  - isid: 1500
          - name: default
            address_families:
              - afi: ipv4
                import:
                  - vrf: RED
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf BLUE ip import isid 1500 all-routes
    # ip import vrf RED all-routes

    - name: Filter an export with a route map (it is created again)
      ale.aos8.aos8_vrf_address_family:
        config:
          - name: RED
            address_families:
              - afi: ipv4
                export:
                  route_map: R1
                  to_all_vrfs: true
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED no ip export
    # vrf RED ip export to-all-vrfs route-map R1

    - name: Prefer the imported routes to the ones of OSPF
      ale.aos8.aos8_vrf_address_family:
        config:
          - name: BLUE
            address_families:
              - afi: ipv4
                distance: 100
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf BLUE ip route-pref import 100

    - name: Read the imports and the exports from the switch
      ale.aos8.aos8_vrf_address_family:
        state: gathered

    - name: Make a VRF match the task exactly (its other imports are removed)
      ale.aos8.aos8_vrf_address_family:
        config:
          - name: BLUE
            address_families:
              - afi: ipv4
                import:
                  - vrf: RED
        state: replaced

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # vrf BLUE no ip import evi 5000
    # vrf BLUE no ip import isid 1500
    # vrf BLUE ip route-pref import 210

    - name: Keep only this configuration, in every VRF
      ale.aos8.aos8_vrf_address_family:
        config:
          - name: RED
            address_families:
              - afi: ipv4
                export: {}
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # vrf BLUE no ip import vrf RED
    # no ip import vrf RED
    # vrf RED no ip export
    # vrf RED ip export all-routes

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_vrf_address_family:
        config:
          - name: GREEN
            address_families:
              - afi: ipv4
                export: {}
                import:
                  - vrf: default
                    route_map: R2
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf GREEN ip export all-routes
    # - vrf GREEN ip import vrf default route-map R2

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_vrf_address_family:
        running_config: |
          vrf RED ip export all-routes
          vrf BLUE ip import vrf RED route-map "R1"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - name: RED
    #   address_families:
    #     - afi: ipv4
    #       export:
    #         to_all_vrfs: false
    # - name: BLUE
    #   address_families:
    #     - afi: ipv4
    #       import:
    #         - vrf: RED
    #           route_map: R1

    - name: Remove the imports and the export of a VRF
      ale.aos8.aos8_vrf_address_family:
        config:
          - name: RED
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED no ip export

    - name: Remove every import and export
      ale.aos8.aos8_vrf_address_family:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf BLUE no ip import isid 1500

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["vrf RED ip export all-routes", "vrf BLUE ip import vrf RED all-routes", "vrf BLUE ip import evi 5000 route-map R1"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"address_families": [{"afi": "ipv4", "export": {"to_all_vrfs": false}}], "name": "RED"}, {"address_families": [{"afi": "ipv4", "import": [{"route_map": "R1", "vrf": "RED"}]}], "name": "BLUE"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf GREEN ip export all-routes", "vrf GREEN ip import vrf default route-map R2"]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
