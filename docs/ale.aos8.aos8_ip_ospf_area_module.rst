.. _ale.aos8.aos8_ip_ospf_area_module:

ale.aos8.aos8_ip_ospf_area
**************************

**Resource module to configure OSPF areas**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages OSPF areas on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of OSPF areas.
   * - – ``area_id``
     - str / **required**
     -
     - Area, as in ``0.0.0.1``. A number, as in ``1``, is accepted too.
   * - – ``default``
     - bool
     -
     - Says that the entry is in the default VRF, which is the case when ``config[].vrf_name`` is left out.
   * - – ``summary``
     - str
     - ``enable``, ``disable``
     - Enables or disables the summary routes sent into the area. A new area has it enabled. ``disable`` is only possible in a ``stub`` or ``nssa`` area.
   * - – ``type``
     - str
     - ``normal``, ``stub``, ``nssa``
     - Type of the area. A new area is ``normal``. The backbone area is always ``normal``.
   * - – ``vrf_name``
     - str
     -
     - Name of the VRF. The default VRF is used when it is left out.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot ospf`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given entry match the task exactly. Attributes that are left out go back to their default value. ``overridden`` makes the whole resource match the task. Areas found on the switch that are not in the task are removed, in every VRF. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_ospfv2``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- OSPF must be loaded in the VRF. ``ale.aos8.aos8_ip_load_ospf`` loads it.
- AOS removes an area even when interfaces are in it. The interfaces keep the area in their configuration.

Examples
--------

.. code-block:: yaml

    - name: Create the backbone area and a stub area without summary routes
      ale.aos8.aos8_ip_ospf_area:
        config:
          - area_id: 0.0.0.0
          - area_id: 0.0.0.2
            type: stub
            summary: disable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip ospf area 0.0.0.0
    # ip ospf area 0.0.0.2
    # ip ospf area 0.0.0.2 type stub
    # ip ospf area 0.0.0.2 summary disable

    - name: Give existing areas and new ones in the same list, one in a VRF
      ale.aos8.aos8_ip_ospf_area:
        config:
          - area_id: '0'
            default: true
          - area_id: '4'
            type: nssa
          - area_id: 0.0.0.0
            vrf_name: RED
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip ospf area 0.0.0.0
    # ip ospf area 0.0.0.4
    # ip ospf area 0.0.0.4 type nssa

    - name: Change the type of an area
      ale.aos8.aos8_ip_ospf_area:
        config:
          - area_id: 0.0.0.4
            type: stub
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip ospf area 0.0.0.4 type stub

    - name: Read the areas from the switch
      ale.aos8.aos8_ip_ospf_area:
        state: gathered

    - name: Give an area without its type (it goes back to the default values)
      ale.aos8.aos8_ip_ospf_area:
        config:
          - area_id: 0.0.0.2
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # ip ospf area 0.0.0.2 type normal

    - name: Keep only two areas (every other area is removed)
      ale.aos8.aos8_ip_ospf_area:
        config:
          - area_id: 0.0.0.0
          - area_id: 0.0.0.4
            type: stub
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip ospf area 0.0.0.2
    # vrf RED no ip ospf area 0.0.0.0

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_ip_ospf_area:
        config:
          - area_id: '1'
            type: normal
            summary: enable
            vrf_name: BLUE
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf BLUE ip ospf area 0.0.0.1

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_ospf_area:
        running_config: "ip ospf area 0.0.0.0\nip ospf area 0.0.0.1\nip ospf area 0.0.0.1 type nssa\nip\
          \ ospf area 0.0.0.1 default-metric 0 \n"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - area_id: 0.0.0.0
    #   type: normal
    #   summary: enable
    # - area_id: 0.0.0.1
    #   type: nssa
    #   summary: enable

    - name: Remove an area
      ale.aos8.aos8_ip_ospf_area:
        config:
          - area_id: 0.0.0.4
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip ospf area 0.0.0.4

    - name: Remove every area
      ale.aos8.aos8_ip_ospf_area:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip ospf area 0.0.0.6
    # no ip ospf area 0.0.0.0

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip ospf area 0.0.0.0", "ip ospf area 0.0.0.2", "ip ospf area 0.0.0.2 type stub", "ip ospf area 0.0.0.2 summary disable"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"area_id": "0.0.0.0", "summary": "enable", "type": "normal"}, {"area_id": "0.0.0.1", "summary": "enable", "type": "nssa"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf BLUE ip ospf area 0.0.0.1"]``

Authors
-------

- AOS8 Ansible Collection (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
