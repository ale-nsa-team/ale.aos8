.. _ale.aos8.aos8_service_redist_source_vrf_module:

ale.aos8.aos8_service_redist_source_vrf
***************************************

**Resource module to configure the routes that a fabric service announces**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the VRFs whose routes an EVPN fabric service announces, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of source VRFs, for each service.
   * - – ``all_routes``
     - bool
     -
     - Announces every route. Either this option or ``config[].route_map`` is needed, except with ``state=deleted``.
   * - – ``default``
     - bool
     -
     - Accepted for the same form as the other modules. An EVPN service is never in the default VRF.
   * - – ``route_map``
     - str
     -
     - Name of the route map that filters the routes. Mutually exclusive with ``config[].all_routes``.
   * - – ``service_id``
     - int / **required**
     -
     - Number of the service.
   * - – ``source_vrf``
     - str / **required**
     -
     - Name of the VRF whose routes are announced. ``default`` is the default VRF. A service always announces the routes of its own VRF, so only an entry with a route map is shown for this VRF.
   * - – ``vrf_name``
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
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` makes the whole resource match the task. Entries found on the switch that are not in the task are removed, in every VRF. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_service_vxlan``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The service must be a fabric service. ``ale.aos8.aos8_service_vxlan`` makes one with ``vpn_type=fabric-vpn``.
- The route map must exist in the source VRF.
- AOS cannot change the route map of an entry. The module removes the entry and creates it again.
- The service needs an IP interface before a source VRF is removed or gets another route map. The module gives a warning when the switch keeps an entry.
- Remove the entries of a service before the service itself.

Examples
--------

.. code-block:: yaml

    - name: Announce every route of a VRF
      ale.aos8.aos8_service_redist_source_vrf:
        config:
          - service_id: 1301
            source_vrf: BLUE
            vrf_name: RED
            all_routes: true
          - service_id: 1302
            source_vrf: RED
            vrf_name: BLUE
            all_routes: true
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1301 redist source-vrf BLUE all-routes
    # vrf BLUE service 1302 redist source-vrf RED all-routes

    - name: Give an existing entry and a new one in the same list
      ale.aos8.aos8_service_redist_source_vrf:
        config:
          - service_id: 1301
            source_vrf: BLUE
            all_routes: true
          - service_id: 1301
            source_vrf: RED
            route_map: R1
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1301 redist source-vrf RED route-map R1

    - name: Filter the routes with a route map (the entry is created again)
      ale.aos8.aos8_service_redist_source_vrf:
        config:
          - service_id: 1301
            source_vrf: BLUE
            route_map: R1
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # vrf RED no service 1301 redist source-vrf BLUE
    # vrf RED service 1301 redist source-vrf BLUE route-map R1

    - name: Read the entries from the switch
      ale.aos8.aos8_service_redist_source_vrf:
        state: gathered

    - name: Keep only one entry (every other one is removed)
      ale.aos8.aos8_service_redist_source_vrf:
        config:
          - service_id: 1301
            source_vrf: BLUE
            all_routes: true
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # vrf RED no service 1301 redist source-vrf RED
    # vrf BLUE no service 1302 redist source-vrf RED
    # vrf RED no service 1301 redist source-vrf BLUE
    # vrf RED service 1301 redist source-vrf BLUE all-routes

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_service_redist_source_vrf:
        config:
          - service_id: 100
            source_vrf: default
            vrf_name: BLUE
            all_routes: true
          - service_id: 130
            source_vrf: BLUE
            default: true
            route_map: R1
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf BLUE service 100 redist source-vrf default all-routes
    # - service 130 redist source-vrf BLUE route-map R1

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_service_redist_source_vrf:
        running_config: |
          vrf RED service 150 redist source-vrf   route-map ROUTEMAP_ALLROUTES
          vrf RED service 150 redist source-vrf EXT  route-map R1
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - service_id: 150
    #   source_vrf: default
    #   vrf_name: RED
    #   all_routes: true
    # - service_id: 150
    #   source_vrf: EXT
    #   vrf_name: RED
    #   route_map: R1

    - name: Remove an entry
      ale.aos8.aos8_service_redist_source_vrf:
        config:
          - service_id: 1301
            source_vrf: BLUE
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED no service 1301 redist source-vrf BLUE

    - name: Remove every entry
      ale.aos8.aos8_service_redist_source_vrf:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf BLUE no service 1302 redist source-vrf RED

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["vrf RED service 1301 redist source-vrf BLUE all-routes", "vrf BLUE service 1302 redist source-vrf RED all-routes"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"all_routes": true, "service_id": 150, "source_vrf": "default", "vrf_name": "RED"}, {"route_map": "R1", "service_id": 150, "source_vrf": "EXT", "vrf_name": "RED"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf BLUE service 100 redist source-vrf default all-routes", "service 130 redist source-vrf BLUE route-map R1"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
