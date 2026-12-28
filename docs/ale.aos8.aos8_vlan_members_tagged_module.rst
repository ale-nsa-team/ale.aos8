.. _ale.aos8.aos8_vlan_members_tagged_module:

ale.aos8.aos8_vlan_members_tagged
*********************************

**Resource module to configure the tagged members of VLANs**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the tagged ports and link aggregates of VLANs on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.
- Untagged members are not part of this resource.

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
     - A list of tagged members. Each entry can give a range of VLANs and a range of members.
   * - – ``agg_id``
     - int
     -
     - Link aggregate, or first one of a range. Required with ``config[].member_type=linkagg``.
   * - – ``agg_id_range_end``
     - int
     -
     - Last link aggregate of the range.
   * - – ``member_type``
     - str / **required**
     - ``port``, ``linkagg``
     - Type of the members.
   * - – ``port``
     - str
     -
     - Port, as in ``1/1/1``, or first port of a range. Required with ``config[].member_type=port``.
   * - – ``port_range_end``
     - str
     -
     - Last port of the range, as in ``8`` or ``1/1/8``.
   * - – ``vlan_id``
     - int / **required**
     -
     - ID of the VLAN, or first VLAN of a range.
   * - – ``vlan_id_range_end``
     - int
     -
     - Last VLAN of the range.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot vlan`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes the tagged members of each given VLAN match the task exactly. Other tagged members of these VLANs are removed. ``overridden`` makes the whole resource match the task. Tagged members found on the switch that are not in the task are removed, in every VLAN. ``deleted`` removes the given members. Without ``config``, the tagged members of every VLAN are removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The VLANs and the link aggregates must exist.
- ``ale.aos8.aos8_l2_interfaces`` manages the same members. Use only one of the two modules for a given VLAN.

Examples
--------

.. code-block:: yaml

    - name: Tag a range of ports and a link aggregate in a range of VLANs
      ale.aos8.aos8_vlan_members_tagged:
        config:
          - vlan_id: 20
            member_type: port
            port: 1/1/5
            vlan_id_range_end: 22
            port_range_end: '7'
          - vlan_id: 20
            member_type: linkagg
            agg_id: 7
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vlan 20-22 members port 1/1/5-7 tagged
    # vlan 20 members linkagg 7 tagged

    - name: Replace the tagged members of a VLAN
      ale.aos8.aos8_vlan_members_tagged:
        config:
          - vlan_id: 21
            member_type: port
            port: 1/1/6
          - vlan_id: 21
            member_type: port
            port: 1/1/9
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # no vlan 21 members port 1/1/5
    # no vlan 21 members port 1/1/7
    # vlan 21 members port 1/1/9 tagged

    - name: Read the tagged members from the switch
      ale.aos8.aos8_vlan_members_tagged:
        state: gathered

    - name: Keep only two members (every other tagged member is removed)
      ale.aos8.aos8_vlan_members_tagged:
        config:
          - vlan_id: 10
            member_type: port
            port: 1/1/1
          - vlan_id: 20
            member_type: port
            port: 1/1/5
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no vlan 20 members port 1/1/6-8
    # no vlan 20 members linkagg 7

    - name: Show the commands for tagged members without connecting to the switch
      ale.aos8.aos8_vlan_members_tagged:
        config:
          - vlan_id: 100
            member_type: port
            port: 1/1/1
            vlan_id_range_end: 110
            port_range_end: '2'
          - vlan_id: 100
            member_type: linkagg
            agg_id: 1
            agg_id_range_end: 2
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vlan 100-110 members port 1/1/1-2 tagged
    # - vlan 100 members linkagg 1 tagged
    # - vlan 100 members linkagg 2 tagged

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_vlan_members_tagged:
        running_config: |
          vlan 20-22 admin-state enable
          vlan 20 members port 1/1/5-6 tagged
          vlan 20 members port 1/1/9 untagged
          vlan 21 members linkagg 5 tagged
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - vlan_id: 20
    #   member_type: port
    #   port: 1/1/5
    #   port_range_end: '6'
    # - vlan_id: 21
    #   member_type: linkagg
    #   agg_id: 5

    - name: Remove a tagged member
      ale.aos8.aos8_vlan_members_tagged:
        config:
          - vlan_id: 20
            member_type: port
            port: 1/1/5
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no vlan 20 members port 1/1/5

    - name: Remove every tagged member
      ale.aos8.aos8_vlan_members_tagged:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no vlan 10 members port 1/1/1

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["vlan 20-22 members port 1/1/5-7 tagged", "vlan 20 members linkagg 7 tagged"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"member_type": "port", "port": "1/1/5", "port_range_end": "6", "vlan_id": 20}, {"agg_id": 5, "member_type": "linkagg", "vlan_id": 21}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vlan 100-110 members port 1/1/1-2 tagged", "vlan 100 members linkagg 1 tagged", "vlan 100 members linkagg 2 tagged"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
