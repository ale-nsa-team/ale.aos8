.. _ale.aos8.aos8_service_bgp_evpn_route_target_module:

ale.aos8.aos8_service_bgp_evpn_route_target
*******************************************

**Resource module to configure the route targets of an EVPN service**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the route targets of EVPN services on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
   * - – ``route_target_mode``
     - str
     - ``auto``, ``manual``
     - ``auto`` removes the route targets, and AOS makes one from the service. ``manual`` uses the ones in ``config[].route_targets``. When it is left out, it is ``manual`` if ``config[].route_targets`` is given, else ``auto``. With ``state=merged``, ``manual`` without ``config[].route_targets`` keeps the route targets of the service.
   * - – ``route_targets``
     - list / elements=dict
     -
     - The route targets. With ``state=merged``, the ones already on the switch stay.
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
     - Number of the service.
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
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given entry match the task exactly. Attributes that are left out go back to their default value. ``overridden`` makes the whole resource match the task. The services that are not in the task go back to ``auto``, in every VRF. ``deleted`` puts the given services back to ``auto``. Without ``config``, this is done for every EVPN service. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_service_vxlan``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- AOS refuses this change while the service is enabled. The module disables the service, makes the change and enables it again.
- A service has up to four import and four export route targets.

Examples
--------

.. code-block:: yaml

    - name: Set the route targets of two services
      ale.aos8.aos8_service_bgp_evpn_route_target:
        config:
          - service_id: 1300
            vrf: RED
            route_target_mode: manual
            route_targets:
              - direction: both
                value: 65001:1300
          - service_id: 1301
            vrf: RED
            route_targets:
              - direction: import
                value: '65001:1'
              - direction: export
                value: 1.1.1.2:2
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 admin-state disable
    # vrf RED service 1300 bgp-evpn route-target both 65001:1300
    # vrf RED service 1300 admin-state enable
    # vrf RED service 1301 admin-state disable
    # vrf RED service 1301 bgp-evpn route-target import 65001:1
    # vrf RED service 1301 bgp-evpn route-target export 1.1.1.2:2
    # vrf RED service 1301 admin-state enable

    - name: Add a route target to a service that has one
      ale.aos8.aos8_service_bgp_evpn_route_target:
        config:
          - service_id: 1300
            route_targets:
              - direction: import
                value: '65001:9'
          - service_id: 1301
            route_targets:
              - direction: import
                value: '65001:1'
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 admin-state disable
    # vrf RED service 1300 bgp-evpn route-target import 65001:9
    # vrf RED service 1300 admin-state enable

    - name: Give the manual mode alone (the route targets are kept)
      ale.aos8.aos8_service_bgp_evpn_route_target:
        config:
          - service_id: 1300
            vrf: RED
            route_target_mode: manual
        state: merged

    # No command is sent: the switch already matches the task

    - name: Read the route targets from the switch
      ale.aos8.aos8_service_bgp_evpn_route_target:
        state: gathered

    - name: Make a service match the task exactly (its other route targets are removed)
      ale.aos8.aos8_service_bgp_evpn_route_target:
        config:
          - service_id: 1300
            route_targets:
              - direction: both
                value: '65001:2'
              - direction: import
                value: '65001:9'
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 admin-state disable
    # vrf RED no service 1300 bgp-evpn route-target both 65001:1300
    # vrf RED service 1300 bgp-evpn route-target both 65001:2
    # vrf RED service 1300 admin-state enable

    - name: Keep the route targets of one service (the others go back to automatic)
      ale.aos8.aos8_service_bgp_evpn_route_target:
        config:
          - service_id: 1301
            route_targets:
              - direction: both
                value: '65001:1'
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # vrf RED service 1300 bgp-evpn route-target auto
    # vrf RED no service 1301 bgp-evpn route-target import 65001:1
    # vrf RED service 1301 bgp-evpn route-target both 65001:1

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_service_bgp_evpn_route_target:
        config:
          - service_id: 100
            vrf: BLUE
            route_targets:
              - direction: both
                value: 65001:100
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf BLUE service 100 bgp-evpn route-target both 65001:100

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_service_bgp_evpn_route_target:
        running_config: |
          vrf RED service 110 vxlan vnid 1100 bgp-evpn enable vlan-xlation enable
          vrf RED service 110 bgp-evpn route-target both 65001:100
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - service_id: 110
    #   vrf: RED
    #   route_target_mode: manual
    #   route_targets:
    #     - direction: both
    #       value: 65001:100

    - name: Go back to automatic route targets
      ale.aos8.aos8_service_bgp_evpn_route_target:
        config:
          - service_id: 1301
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1301 admin-state disable
    # vrf RED service 1301 bgp-evpn route-target auto
    # vrf RED service 1301 admin-state enable

    - name: Go back to automatic route targets for every service
      ale.aos8.aos8_service_bgp_evpn_route_target:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1302 bgp-evpn route-target auto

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["vrf RED service 1300 admin-state disable", "vrf RED service 1300 bgp-evpn route-target both 65001:1300", "vrf RED service 1300 admin-state enable", "vrf RED service 1301 admin-state disable", "vrf RED service 1301 bgp-evpn route-target import 65001:1", "vrf RED service 1301 bgp-evpn route-target export 1.1.1.2:2", "vrf RED service 1301 admin-state enable"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"route_target_mode": "manual", "route_targets": [{"direction": "both", "value": "65001:100"}], "service_id": 110, "vrf": "RED"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf BLUE service 100 bgp-evpn route-target both 65001:100"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
