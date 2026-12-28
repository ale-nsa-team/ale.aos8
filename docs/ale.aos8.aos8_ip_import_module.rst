.. _ale.aos8.aos8_ip_import_module:

ale.aos8.aos8_ip_import
***********************

**Resource module to configure the import of routes**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the routes that a VRF imports from the global route table on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8. The routes come from another VRF, an EVPN instance or an SPB service.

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
     - A list of imports.
   * - – ``all_routes``
     - bool
     -
     - Imports every route. Either this option or ``config[].route_map`` is needed, except with ``state=deleted``.
   * - – ``dest_vrf_name``
     - str
     -
     - Name of the VRF that receives the routes. The default VRF is used when it is left out.
   * - – ``evi``
     - int
     -
     - EVPN instance. It is needed when ``config[].source_type=evi``.
   * - – ``isid``
     - int
     -
     - SPB service. It is needed when ``config[].source_type=isid``.
   * - – ``route_map``
     - str
     -
     - Name of the route map that filters the routes. Mutually exclusive with ``config[].all_routes``.
   * - – ``source_type``
     - str / **required**
     - ``vrf``, ``isid``, ``evi``
     - Where the routes come from.
   * - – ``src_vrf_default``
     - bool
     -
     - Imports the routes of the default VRF.
   * - – ``src_vrf_name``
     - str
     -
     - Name of the source VRF. It is needed when ``config[].source_type=vrf``, unless ``config[].src_vrf_default`` is ``true``.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot ip-routing`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` makes the whole resource match the task. Imports found on the switch that are not in the task are removed, in every VRF. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_vrf_address_family``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The source VRF exports its routes with ``ale.aos8.aos8_ip_export``.
- AOS cannot change an import. The module removes it and creates it again.
- The route map must exist in the destination VRF.

Examples
--------

.. code-block:: yaml

    - name: Import every route of another VRF and of an EVPN instance
      ale.aos8.aos8_ip_import:
        config:
          - source_type: vrf
            src_vrf_name: RED
            all_routes: true
          - source_type: evi
            evi: 5000
            dest_vrf_name: BLUE
            all_routes: true
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip import vrf RED all-routes
    # vrf BLUE ip import evi 5000 all-routes

    - name: Give an existing import and new ones in the same list
      ale.aos8.aos8_ip_import:
        config:
          - source_type: vrf
            src_vrf_name: RED
            all_routes: true
          - source_type: isid
            isid: 1500
            all_routes: true
          - source_type: vrf
            src_vrf_default: true
            dest_vrf_name: RED
            all_routes: true
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip import isid 1500 all-routes
    # vrf RED ip import vrf default all-routes

    - name: Filter an import with a route map (it is created again)
      ale.aos8.aos8_ip_import:
        config:
          - source_type: vrf
            src_vrf_name: RED
            route_map: R1
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # no ip import vrf RED
    # ip import vrf RED route-map R1

    - name: Read the imports from the switch
      ale.aos8.aos8_ip_import:
        state: gathered

    - name: Keep only one import (every other one is removed)
      ale.aos8.aos8_ip_import:
        config:
          - source_type: vrf
            src_vrf_name: RED
            all_routes: true
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip import isid 1500
    # vrf BLUE no ip import evi 5000
    # vrf RED no ip import vrf default
    # ip import vrf RED all-routes

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_ip_import:
        config:
          - source_type: vrf
            src_vrf_name: GREEN
            route_map: ONLY-LOOPBACKS
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip import vrf GREEN route-map ONLY-LOOPBACKS

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_import:
        running_config: |
          ip import evi 50 all-routes
          vrf RED ip import vrf default all-routes
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - source_type: evi
    #   evi: 50
    #   all_routes: true
    # - source_type: vrf
    #   src_vrf_default: true
    #   dest_vrf_name: RED
    #   all_routes: true

    - name: Remove an import
      ale.aos8.aos8_ip_import:
        config:
          - source_type: vrf
            src_vrf_name: RED
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip import vrf RED

    - name: Remove every import
      ale.aos8.aos8_ip_import:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf BLUE no ip import vrf RED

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip import vrf RED all-routes", "vrf BLUE ip import evi 5000 all-routes"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"all_routes": true, "evi": 50, "source_type": "evi"}, {"all_routes": true, "dest_vrf_name": "RED", "source_type": "vrf", "src_vrf_default": true}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["ip import vrf GREEN route-map ONLY-LOOPBACKS"]``

Authors
-------

- ALE AOS8 Ansible Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
