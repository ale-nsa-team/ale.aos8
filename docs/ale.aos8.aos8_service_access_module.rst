.. _ale.aos8.aos8_service_access_module:

ale.aos8.aos8_service_access
****************************

**Resource module to configure service access ports**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module configures the ports and link aggregates that connect devices to the services, with their EVPN Ethernet segment, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of ports and link aggregates.
   * - – ``agg_id``
     - int
     -
     - Number of the link aggregate. Mutually exclusive with ``config[].port``.
   * - – ``agg_id_range_end``
     - int
     -
     - Last number, to configure a range of link aggregates.
   * - – ``description``
     - str
     -
     - Description of the port.
   * - – ``es_description``
     - str
     -
     - Description of the Ethernet segment. AOS keeps only one description for a port, so this is another name for ``config[].description``.
   * - – ``esi``
     - str
     -
     - Identifier of the Ethernet segment, five bytes, for example ``00:00:04:05:06``. AOS needs it on a static link aggregate, and makes one by itself on the others.
   * - – ``evpn_ethernet_segment``
     - str
     - ``enable``, ``disable``
     - Makes the port an EVPN Ethernet segment. The default value is ``disable``. It needs ``config[].vlan_xlation=enable``. The access ports of an EVPN service need it to be announced to the other switches.
   * - – ``hybrid``
     - str
     - ``enable``, ``disable``
     - Keeps the port usable for VLANs too. The default value is ``disable``.
   * - – ``multi_homing``
     - str
     - ``all-active``, ``single-active``
     - Mode of the Ethernet segment, for a link aggregate. The default value is ``single-active``.
   * - – ``port``
     - str
     -
     - Port, or range of ports, for example ``1/1/5`` or ``1/1/5-8``. Mutually exclusive with ``config[].agg_id``.
   * - – ``vlan_xlation``
     - str
     - ``enable``, ``disable``
     - VLAN translation. It must be enabled for an Ethernet segment. With ``state=replaced`` and ``state=overridden``, it does not change when it is left out.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot svcmgr`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given entry match the task exactly. Attributes that are left out go back to their default value. ``overridden`` makes the whole resource match the task. Access ports found on the switch that are not in the task are removed. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- AOS enables the VLAN translation of the port by itself when an EVPN service gets an access point on it.
- AOS keeps the identifier and the mode of an Ethernet segment, even after it is disabled. To change one of them, remove the access port first.
- AOS refuses to remove an access port that has access points. ``ale.aos8.aos8_service_sap`` removes them.

Examples
--------

.. code-block:: yaml

    - name: Make access ports, one of them with a description
      ale.aos8.aos8_service_access:
        config:
          - port: 1/1/21
            description: to server
            vlan_xlation: enable
          - port: 1/1/22-23
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # service access port 1/1/21 description "to server" vlan-xlation enable
    # service access port 1/1/22
    # service access port 1/1/23

    - name: Make link aggregates EVPN Ethernet segments
      ale.aos8.aos8_service_access:
        config:
          - agg_id: 41
            vlan_xlation: enable
            evpn_ethernet_segment: enable
            esi: 00:00:04:05:06
            multi_homing: all-active
            es_description: rack 4
          - agg_id: 42
            vlan_xlation: enable
            evpn_ethernet_segment: enable
            esi: 00:00:04:05:07
            multi_homing: single-active
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # service access linkagg 41 description "rack 4" vlan-xlation enable evpn-ethernet-segment enable esi 00:00:04:05:06 multi-homing all-active
    # service access linkagg 42 vlan-xlation enable evpn-ethernet-segment enable esi 00:00:04:05:07

    - name: Give existing ports in the same list as a change
      ale.aos8.aos8_service_access:
        config:
          - port: 1/1/21
            description: to server
          - port: 1/1/22
            hybrid: enable
          - port: 1/1/23
            evpn_ethernet_segment: enable
            vlan_xlation: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # service access port 1/1/22 hybrid enable
    # service access port 1/1/23 vlan-xlation enable evpn-ethernet-segment enable

    - name: Read the access ports from the switch
      ale.aos8.aos8_service_access:
        state: gathered

    - name: Make ports match the task exactly (the options left out go back to their default value)
      ale.aos8.aos8_service_access:
        config:
          - port: 1/1/21
          - port: 1/1/22
            hybrid: disable
          - port: 1/1/23
            evpn_ethernet_segment: disable
            vlan_xlation: disable
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # service access port 1/1/21 no description
    # service access port 1/1/22 hybrid disable
    # service access port 1/1/23 evpn-ethernet-segment disable
    # service access port 1/1/23 vlan-xlation disable

    - name: Keep only one access port (every other one is removed)
      ale.aos8.aos8_service_access:
        config:
          - port: 1/1/21
            description: server
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no service access port 1/1/22
    # no service access port 1/1/23
    # no service access linkagg 41
    # no service access linkagg 42
    # service access port 1/1/21 description "server"

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_service_access:
        config:
          - agg_id: 10
            agg_id_range_end: 11
            description: to rack 5
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - service access linkagg 10 description "to rack 5"
    # - service access linkagg 11 description "to rack 5"

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_service_access:
        running_config: "service access port 1/1/5 hybrid enable \nservice access linkagg 10 vlan-xlation\
          \ enable evpn-ethernet-segment enable multi-homing all-active description \"ten\"\n"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - port: 1/1/5
    #   hybrid: enable
    # - agg_id: 10
    #   vlan_xlation: enable
    #   evpn_ethernet_segment: enable
    #   multi_homing: all-active
    #   description: ten

    - name: Remove an access port
      ale.aos8.aos8_service_access:
        config:
          - port: 1/1/21
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no service access port 1/1/21

    - name: Remove every access port
      ale.aos8.aos8_service_access:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no service access port 1/1/22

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["service access port 1/1/21 description \"to server\" vlan-xlation enable", "service access port 1/1/22", "service access port 1/1/23"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"hybrid": "enable", "port": "1/1/5"}, {"agg_id": 10, "description": "ten", "evpn_ethernet_segment": "enable", "multi_homing": "all-active", "vlan_xlation": "enable"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["service access linkagg 10 description \"to rack 5\"", "service access linkagg 11 description \"to rack 5\""]``

Authors
-------

- ALE Engineering Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
