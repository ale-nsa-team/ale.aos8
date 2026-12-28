.. _ale.aos8.aos8_ip_export_module:

ale.aos8.aos8_ip_export
***********************

**Resource module to configure the export of routes**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the routes that a VRF exports to the global route table on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of exports, one for each VRF at most.
   * - – ``export_type``
     - str
     - ``all_routes``, ``route_map``, ``to_all_vrfs_all_routes``, ``to_all_vrfs_route_map``
     - What is exported and to whom. It is needed, except with ``state=deleted``. ``all_routes`` exports every route, and ``route_map`` the ones that the route map permits. ``to_all_vrfs_all_routes`` and ``to_all_vrfs_route_map`` do the same directly to every other VRF.
   * - – ``route_map``
     - str
     -
     - Name of the route map. It is needed when ``config[].export_type`` is ``route_map`` or ``to_all_vrfs_route_map``.
   * - – ``vrf_name``
     - str
     -
     - Name of the VRF that exports its routes. The default VRF is used when it is left out.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot ip-routing`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` makes the whole resource match the task. Exports found on the switch that are not in the task are removed, in every VRF. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_vrf_address_family``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- A VRF has one export. AOS cannot change it, so the module removes it and creates it again.
- Another VRF receives the routes with ``ale.aos8.aos8_ip_import``, except when they are exported to every VRF.
- The route map must exist in the source VRF.

Examples
--------

.. code-block:: yaml

    - name: Export the routes of two VRFs
      ale.aos8.aos8_ip_export:
        config:
          - vrf_name: RED
            export_type: all_routes
          - vrf_name: BLUE
            export_type: to_all_vrfs_all_routes
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip export all-routes
    # vrf BLUE ip export to-all-vrfs all-routes

    - name: Give an existing export and a new one in the same list
      ale.aos8.aos8_ip_export:
        config:
          - vrf_name: RED
            export_type: all_routes
          - export_type: all_routes
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip export all-routes

    - name: Filter an export with a route map (it is created again)
      ale.aos8.aos8_ip_export:
        config:
          - vrf_name: RED
            export_type: route_map
            route_map: R1
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # vrf RED no ip export
    # vrf RED ip export route-map R1

    - name: Export the filtered routes to every VRF
      ale.aos8.aos8_ip_export:
        config:
          - vrf_name: RED
            export_type: to_all_vrfs_route_map
            route_map: R1
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED no ip export
    # vrf RED ip export to-all-vrfs route-map R1

    - name: Read the exports from the switch
      ale.aos8.aos8_ip_export:
        state: gathered

    - name: Keep only one export (every other one is removed)
      ale.aos8.aos8_ip_export:
        config:
          - vrf_name: RED
            export_type: all_routes
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip export
    # vrf BLUE no ip export
    # vrf RED ip export all-routes

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_ip_export:
        config:
          - vrf_name: GREEN
            export_type: all_routes
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf GREEN ip export all-routes

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_export:
        running_config: |
          vrf RED ip export route-map "R1"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - vrf_name: RED
    #   export_type: route_map
    #   route_map: R1

    - name: Remove the export of a VRF
      ale.aos8.aos8_ip_export:
        config:
          - vrf_name: RED
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED no ip export

    - name: Remove every export
      ale.aos8.aos8_ip_export:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf BLUE no ip export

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["vrf RED ip export all-routes", "vrf BLUE ip export to-all-vrfs all-routes"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"export_type": "route_map", "route_map": "R1", "vrf_name": "RED"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf GREEN ip export all-routes"]``

Authors
-------

- ALE AOS8 Ansible Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
