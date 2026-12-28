.. _ale.aos8.aos8_service_vpls_module:

ale.aos8.aos8_service_vpls
**************************

**Resource module to configure VPLS services**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module creates, changes and removes VPLS services on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
   * - – ``description``
     - str
     -
     - Description of the service.
   * - – ``service_id``
     - int / **required**
     -
     - Number of the service, from 1 to 32767.
   * - – ``service_mtu``
     - int
     -
     - Largest frame of the service, in bytes, from 64 to 9198. The default value is ``1500``.
   * - – ``signaling``
     - str
     - ``ldp``, ``bgp``
     - Protocol that builds the pseudowires. It is needed to create a service.
   * - – ``stats``
     - str
     - ``enable``, ``disable``
     - Statistics of the service. The default value is ``disable``.
   * - – ``ve_id``
     - int
     -
     - VPLS edge identifier, from 1 to 1000. It is needed when ``config[].signaling=bgp``.
   * - – ``vpls_id``
     - int
     -
     - VPLS identifier, from 1 to 2147483647. It is needed to create a service.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot svcmgr`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given entry match the task exactly. Attributes that are left out go back to their default value. ``overridden`` makes the whole resource match the task. VPLS services found on the switch that are not in the task are removed. Services of another type stay. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The VPLS identifier, the signaling, the VE identifier and the MTU of a service cannot change. Remove the service first.
- AOS refuses to remove a service that has access points.

Examples
--------

.. code-block:: yaml

    - name: Create VPLS services
      ale.aos8.aos8_service_vpls:
        config:
          - service_id: 1310
            vpls_id: 1310
            signaling: ldp
          - service_id: 1311
            vpls_id: 1311
            signaling: bgp
            ve_id: 5
            description: site b
            stats: enable
            admin_state: disable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # service 1310 vpls vplsid 1310 signaling ldp
    # service 1311 vpls vplsid 1311 signaling bgp ve-id 5 description "site b" stats enable admin-state disable

    - name: Change a service and create another one
      ale.aos8.aos8_service_vpls:
        config:
          - service_id: 1311
            admin_state: enable
          - service_id: 1312
            vpls_id: 1312
            signaling: ldp
            service_mtu: 9000
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # service 1311 admin-state enable
    # service 1312 vpls vplsid 1312 signaling ldp service-mtu 9000

    - name: Read the services from the switch
      ale.aos8.aos8_service_vpls:
        state: gathered

    - name: Make a service match the task exactly (the options left out go back to their default value)
      ale.aos8.aos8_service_vpls:
        config:
          - service_id: 1311
            vpls_id: 1311
            signaling: bgp
            ve_id: 5
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # no service 1311 description
    # service 1311 stats disable

    - name: Keep only one service (every other VPLS service is removed)
      ale.aos8.aos8_service_vpls:
        config:
          - service_id: 1310
            vpls_id: 1310
            signaling: ldp
            description: site a
            stats: disable
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no service 1311
    # no service 1312
    # service 1310 description "site a"

    - name: Show the command without connecting to the switch
      ale.aos8.aos8_service_vpls:
        config:
          - service_id: 20
            vpls_id: 20
            signaling: ldp
            service_mtu: 9000
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - service 20 vpls vplsid 20 signaling ldp service-mtu 9000

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_service_vpls:
        running_config: |
          service 171 vpls vplsid 171 signaling bgp ve-id 5 description "vpls b" admin-state disable
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - service_id: 171
    #   vpls_id: 171
    #   signaling: bgp
    #   ve_id: 5
    #   description: vpls b
    #   admin_state: disable

    - name: Remove a service
      ale.aos8.aos8_service_vpls:
        config:
          - service_id: 1310
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no service 1310

    - name: Remove every VPLS service
      ale.aos8.aos8_service_vpls:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no service 1311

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["service 1310 vpls vplsid 1310 signaling ldp", "service 1311 vpls vplsid 1311 signaling bgp ve-id 5 description \"site b\" stats enable admin-state disable"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"admin_state": "disable", "description": "vpls b", "service_id": 171, "signaling": "bgp", "ve_id": 5, "vpls_id": 171}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["service 20 vpls vplsid 20 signaling ldp service-mtu 9000"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
