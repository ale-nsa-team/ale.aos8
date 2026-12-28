.. _ale.aos8.aos8_service_sap_module:

ale.aos8.aos8_service_sap
*************************

**Resource module to configure service access points**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module configures service access points (SAP) on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8. A SAP maps the traffic of an access port to a service.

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
     - A list of service access points.
   * - – ``admin_state``
     - str
     - ``enable``, ``disable``
     - Administrative state. The default value is ``enable``.
   * - – ``description``
     - str
     -
     - Description of the SAP.
   * - – ``linkagg``
     - dict
     -
     - Link aggregate. Mutually exclusive with ``config[].port``.
   * - – – ``agg_id``
     - int / **required**
     -
     - Number of the link aggregate.
   * - – – ``agg_id2``
     - int
     -
     - Last number, for a range of link aggregates.
   * - – ``port``
     - str
     -
     - Access port, or range of ports, for example ``1/1/5`` or ``1/1/5-8``. Mutually exclusive with ``config[].linkagg``.
   * - – ``priority``
     - int
     -
     - Priority of the frames, from 0 to 7, when ``config[].trusted=un-trusted``. The default value is 0.
   * - – ``sap_id``
     - str
     -
     - The traffic of the port that goes to the service. The default value is ``0``, the traffic without a tag. The other values are a VLAN such as ``10``, a range such as ``30-32``, an outer and an inner VLAN such as ``20.30``, and ``all``. A colon in front is accepted.
   * - – ``service_id``
     - int / **required**
     -
     - Number of the service.
   * - – ``stats``
     - str
     - ``enable``, ``disable``
     - Statistics of the SAP. The default value is ``disable``.
   * - – ``tcp_mss``
     - dict
     -
     - Largest TCP segment.
   * - – – ``num``
     - int
     -
     - The value in bytes, from 500 to 1410.
   * - – – ``overlay_profile``
     - str
     - ``spb``, ``ethernet``
     - The value for an overlay network, ``spb`` for 1380 bytes or ``ethernet`` for 1402 bytes. Mutually exclusive with ``config[].tcp_mss.num``.
   * - – ``trusted``
     - str
     - ``trusted``, ``un-trusted``
     - Keeps the priority of the frames, or replaces it by ``config[].priority``. The default value is ``trusted``.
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
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given entry match the task exactly. Attributes that are left out go back to their default value. ``overridden`` makes the whole resource match the task. SAPs found on the switch that are not in the task are removed, in every VRF and for every type of service. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The service must exist, and the port must be an access port. ``ale.aos8.aos8_service_access`` makes one.
- The access port of an EVPN service must be an Ethernet segment for the service to be announced to the other switches. ``ale.aos8.aos8_service_access`` makes one with ``vlan_xlation=enable`` and ``evpn_ethernet_segment=enable``. This module gives a warning when the port is not one.
- AOS does not have statistics for the SAPs of a VXLAN service.
- ``config[].tcp_mss`` depends on the model of the switch. It was not tested.

Examples
--------

.. code-block:: yaml

    - name: Map the traffic of access ports to EVPN services
      ale.aos8.aos8_service_sap:
        config:
          - service_id: 1300
            vrf: RED
            port: 1/1/21
            sap_id: '10'
            description: server 1
          - service_id: 1301
            vrf: RED
            sap_id: '20'
            linkagg:
              agg_id: 41
          - service_id: 1301
            vrf: RED
            port: 1/1/21-22
            sap_id: :20
            admin_state: disable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 sap port 1/1/21:10 description "server 1"
    # vrf RED service 1301 sap linkagg 41:20
    # vrf RED service 1301 sap port 1/1/21:20 admin-state disable
    # vrf RED service 1301 sap port 1/1/22:20 admin-state disable

    - name: Use the other forms of a SAP
      ale.aos8.aos8_service_sap:
        config:
          - service_id: 1300
            port: 1/1/21
            sap_id: 30-32
          - service_id: 1300
            port: 1/1/21
            sap_id: '20.30'
          - service_id: 1300
            port: 1/1/21
          - service_id: 1310
            port: 1/1/22
            sap_id: '40'
            vrf: default
            stats: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 sap port 1/1/21:30-32
    # vrf RED service 1300 sap port 1/1/21:20.30
    # vrf RED service 1300 sap port 1/1/21:0
    # service 1310 sap port 1/1/22:40 stats enable

    - name: Change the options of a SAP and enable another one
      ale.aos8.aos8_service_sap:
        config:
          - service_id: 1300
            port: 1/1/21
            sap_id: '10'
            trusted: un-trusted
            priority: 5
          - service_id: 1301
            port: 1/1/22
            sap_id: '20'
            admin_state: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 sap port 1/1/21:10 un-trusted 5
    # vrf RED service 1301 sap port 1/1/22:20 admin-state enable

    - name: Read the SAPs from the switch
      ale.aos8.aos8_service_sap:
        state: gathered

    - name: Make a SAP match the task exactly (the options left out go back to their default value)
      ale.aos8.aos8_service_sap:
        config:
          - service_id: 1300
            vrf: RED
            port: 1/1/21
            sap_id: '10'
            trusted: trusted
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # vrf RED no service 1300 sap port 1/1/21:10 description
    # vrf RED service 1300 sap port 1/1/21:10 trusted

    - name: Keep only one SAP (every other one is removed)
      ale.aos8.aos8_service_sap:
        config:
          - service_id: 1301
            vrf: RED
            stats: disable
            linkagg:
              agg_id: 41
            sap_id: '20'
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # vrf RED no service 1300 sap port 1/1/21:10
    # vrf RED no service 1300 sap port 1/1/21:20.30
    # no service 1310 sap port 1/1/22:40

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_service_sap:
        config:
          - service_id: 100
            vrf: BLUE
            linkagg:
              agg_id: 10
              agg_id2: 11
            sap_id: all
            tcp_mss:
              num: 1300
          - service_id: 200
            port: 1/1/5
            tcp_mss:
              overlay_profile: ethernet
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf BLUE service 100 sap linkagg 10:all tcp-mss 1300
    # - vrf BLUE service 100 sap linkagg 11:all tcp-mss 1300
    # - service 200 sap port 1/1/5:0 tcp-mss overlay-profile ethernet

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_service_sap:
        running_config: |
          vrf RED service 100 sap port 1/1/8:10 un-trusted 6 description "d" admin-state disable
          service 130 sap linkagg 10:all
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - service_id: 100
    #   vrf: RED
    #   port: 1/1/8
    #   sap_id: '10'
    #   description: d
    #   trusted: un-trusted
    #   priority: 6
    #   admin_state: disable
    # - service_id: 130
    #   linkagg:
    #     agg_id: 10
    #   sap_id: all
    #   admin_state: enable

    - name: Remove a SAP
      ale.aos8.aos8_service_sap:
        config:
          - service_id: 1301
            linkagg:
              agg_id: 41
            sap_id: '20'
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED no service 1301 sap linkagg 41:20

    - name: Remove every SAP
      ale.aos8.aos8_service_sap:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no service 1310 sap port 1/1/22:40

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["vrf RED service 1300 sap port 1/1/21:10 description \"server 1\"", "vrf RED service 1301 sap linkagg 41:20", "vrf RED service 1301 sap port 1/1/21:20 admin-state disable", "vrf RED service 1301 sap port 1/1/22:20 admin-state disable"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"admin_state": "disable", "description": "d", "port": "1/1/8", "priority": 6, "sap_id": "10", "service_id": 100, "trusted": "un-trusted", "vrf": "RED"}, {"admin_state": "enable", "linkagg": {"agg_id": 10}, "sap_id": "all", "service_id": 130}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf BLUE service 100 sap linkagg 10:all tcp-mss 1300", "vrf BLUE service 100 sap linkagg 11:all tcp-mss 1300", "service 200 sap port 1/1/5:0 tcp-mss overlay-profile ethernet"]``

Authors
-------

- ALE AOS8 Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
