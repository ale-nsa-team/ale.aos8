.. _ale.aos8.aos8_service_spb_module:

ale.aos8.aos8_service_spb
*************************

**Resource module to configure SPB services**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module creates, changes and removes SPB services on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8. A service is a layer 2 network of the SPB fabric, identified by its I-SID.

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
   * - – ``bvlan``
     - int
     -
     - B-VLAN that carries the service. It is needed to create a service.
   * - – ``description``
     - str
     -
     - Description of the service.
   * - – ``isid``
     - int
     -
     - I-SID of the service, from 256 to 16777214. It is the same on every switch. It is needed to create a service.
   * - – ``multicast_mode``
     - str
     - ``head-end``, ``tandem``
     - How the service sends broadcast and multicast traffic. The default value is ``head-end``. AOS refuses this change while the service is enabled. The module disables the service, makes the change and enables it again.
   * - – ``service_id``
     - int / **required**
     -
     - Number of the service, from 1 to 32767.
   * - – ``service_type``
     - str
     - ``e-lan``, ``e-line``, ``e-tree``
     - ``e-lan`` connects many sites, ``e-line`` connects two, and ``e-tree`` connects many sites that do not all exchange traffic. The default value is ``e-lan``. To change to ``e-line``, the service needs ``config[].multicast_mode=head-end``, ``config[].vlan_xlation=disable`` and one access point at most. ``e-tree`` is set when the service is created, and cannot change. AOS 8.11.69.R02 accepts it, AOS 8.11.162.R01 does not.
   * - – ``vlan_xlation``
     - str
     - ``enable``, ``disable``
     - VLAN translation. The default value is ``disable``. AOS also changes it on the access ports of the service. With ``state=replaced`` and ``state=overridden``, it does not change when it is left out.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot svcmgr`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given entry match the task exactly. Attributes that are left out go back to their default value. ``overridden`` makes the whole resource match the task. SPB services found on the switch that are not in the task are removed. Services of another type stay. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The I-SID and the B-VLAN of a service cannot change. Remove the service first.
- The module disables a service before it removes it, as AOS needs when another switch has the same service. It refuses to remove a service that has access points. Remove the IP interface of a service before the service.
- ``ale.aos8.aos8_spb_global`` creates the B-VLANs. ``ale.aos8.aos8_service_access`` and ``ale.aos8.aos8_service_sap`` connect the ports to the service, and ``ale.aos8.aos8_l3_interfaces`` gives it an IP interface.

Examples
--------

.. code-block:: yaml

    - name: Create SPB services
      ale.aos8.aos8_service_spb:
        config:
          - service_id: 1310
            isid: 11310
            bvlan: 4001
            description: cameras
          - service_id: 1311
            isid: 11311
            bvlan: 4002
            multicast_mode: tandem
            vlan_xlation: enable
            admin_state: disable
          - service_id: 1312
            isid: 11312
            bvlan: 4001
            service_type: e-line
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # service 1310 spb isid 11310 bvlan 4001 description "cameras"
    # service 1311 spb isid 11311 bvlan 4002 multicast-mode tandem vlan-xlation enable admin-state disable
    # service 1312 spb isid 11312 bvlan 4001 pseudo-wire enable

    - name: Change the services
      ale.aos8.aos8_service_spb:
        config:
          - service_id: 1310
            multicast_mode: tandem
            description: cameras floor 1
          - service_id: 1311
            admin_state: enable
          - service_id: 1312
            service_type: e-lan
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # service 1310 admin-state disable
    # service 1310 multicast-mode tandem
    # service 1310 description "cameras floor 1"
    # service 1310 admin-state enable
    # service 1311 admin-state enable
    # service 1312 pseudo-wire disable

    - name: Read the services from the switch
      ale.aos8.aos8_service_spb:
        state: gathered

    - name: Make a service match the task exactly (the options left out go back to their default value)
      ale.aos8.aos8_service_spb:
        config:
          - service_id: 1310
            isid: 11310
            bvlan: 4001
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # service 1310 admin-state disable
    # service 1310 multicast-mode head-end
    # no service 1310 description
    # service 1310 admin-state enable

    - name: Keep only one service (every other SPB service is removed)
      ale.aos8.aos8_service_spb:
        config:
          - service_id: 1312
            isid: 11312
            bvlan: 4001
            service_type: e-line
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # service 1310 admin-state disable
    # no service 1310
    # service 1311 admin-state disable
    # no service 1311
    # service 1312 pseudo-wire enable

    - name: Create an E-Tree
      ale.aos8.aos8_service_spb:
        config:
          - service_id: 1311
            isid: 11311
            bvlan: 4001
            service_type: e-tree
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # service 1311 spb isid 11311 bvlan 4001 e-tree enable

    - name: Show the command without connecting to the switch
      ale.aos8.aos8_service_spb:
        config:
          - service_id: 20
            isid: 10020
            bvlan: 4001
            description: voice
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - service 20 spb isid 10020 bvlan 4001 description "voice"

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_service_spb:
        running_config: |
          service 100 spb isid 10100 bvlan 4001 multicast-mode tandem description "voice" vlan-xlation enable
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - service_id: 100
    #   isid: 10100
    #   bvlan: 4001
    #   multicast_mode: tandem
    #   description: voice
    #   vlan_xlation: enable
    #   admin_state: enable

    - name: Remove a service
      ale.aos8.aos8_service_spb:
        config:
          - service_id: 1312
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # service 1312 admin-state disable
    # no service 1312

    - name: Remove every SPB service
      ale.aos8.aos8_service_spb:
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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["service 1310 spb isid 11310 bvlan 4001 description \"cameras\"", "service 1311 spb isid 11311 bvlan 4002 multicast-mode tandem vlan-xlation enable admin-state disable", "service 1312 spb isid 11312 bvlan 4001 pseudo-wire enable"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"admin_state": "enable", "bvlan": 4001, "description": "voice", "isid": 10100, "multicast_mode": "tandem", "service_id": 100, "vlan_xlation": "enable"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["service 20 spb isid 10020 bvlan 4001 description \"voice\""]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
