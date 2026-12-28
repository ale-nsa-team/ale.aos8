.. _ale.aos8.aos8_ospf_interfaces_module:

ale.aos8.aos8_ospf_interfaces
*****************************

**Resource module to configure OSPF interfaces**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the OSPF interfaces, with all their options, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of OSPF interfaces.
   * - – ``admin_state``
     - str
     - ``enable``, ``disable``
     - Administrative state of the OSPF interface. The default value is ``disable``.
   * - – ``area_id``
     - str
     -
     - Area, as in ``0.0.0.1``. A number, as in ``1``, is accepted too. An interface needs an area. With ``state=replaced`` and ``state=overridden``, it does not change when it is left out, because AOS has no command to remove it.
   * - – ``bfd``
     - bool
     -
     - BFD on the interface. It must also be enabled for OSPF, with ``ale.aos8.aos8_ospfv2``, and on the switch.
   * - – ``cost``
     - int
     -
     - Cost of the interface, from 0 to 65535. The default value is 1.
   * - – ``dead_interval``
     - int
     -
     - Time without a hello packet after which a neighbor is lost, in seconds, from 1 to 65535. The default value is 40.
   * - – ``hello_interval``
     - int
     -
     - Time between two hello packets, in seconds, from 0 to 65535. The default value is 10. With 0, the interface is passive.
   * - – ``name``
     - str / **required**
     -
     - Name of the IP interface. It is case sensitive and can contain spaces.
   * - – ``network``
     - str
     - ``broadcast``, ``point-to-point``, ``non-broadcast``, ``point-to-multipoint``
     - Type of the network. The default value is ``broadcast``.
   * - – ``priority``
     - int
     -
     - Priority to become the designated router, from 0 to 255. The default value is 1, and 0 makes the switch ineligible.
   * - – ``retransmit_interval``
     - int
     -
     - Time between two retransmissions, in seconds, from 0 to 3600. The default value is 5.
   * - – ``transmit_delay``
     - int
     -
     - Estimated time to send an update, in seconds, from 0 to 3600. The default value is 1.
   * - – ``vrf``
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
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given entry match the task exactly. Attributes that are left out go back to their default value. ``overridden`` makes the whole resource match the task. OSPF interfaces found on the switch that are not in the task are removed from OSPF, in every VRF. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- AOS changes the priority, the hello interval and the dead interval only while the OSPF interface is disabled. The module disables it, makes the change and enables it again, which restarts its adjacencies.
- OSPF must be loaded in the VRF. ``ale.aos8.aos8_ospfv2`` loads it, and creates the areas.
- The IP interface must exist and have an address.
- Removing an interface from OSPF removes its OSPF options. The IP interface stays.
- AOS accepts an area that does not exist and answers with a warning, which the module shows.

Examples
--------

.. code-block:: yaml

    - name: Configure OSPF interfaces
      ale.aos8.aos8_ospf_interfaces:
        config:
          - name: val 31
            area_id: 0.0.0.0
            network: point-to-point
            cost: 10
            bfd: true
            admin_state: enable
          - name: red33
            vrf: RED
            area_id: '0'
            admin_state: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip ospf interface "val 31"
    # ip ospf interface "val 31" area 0.0.0.0
    # ip ospf interface "val 31" type point-to-point
    # ip ospf interface "val 31" cost 10
    # ip ospf interface "val 31" bfd-state enable
    # ip ospf interface "val 31" admin-state enable
    # vrf RED ip ospf interface "red33"
    # vrf RED ip ospf interface "red33" area 0.0.0.0
    # vrf RED ip ospf interface "red33" admin-state enable

    - name: Give an existing interface and a new one in the same list
      ale.aos8.aos8_ospf_interfaces:
        config:
          - name: val 31
            network: point-to-point
            hello_interval: 10
            dead_interval: 40
          - name: val32
            area_id: 0.0.0.7
            network: broadcast
            priority: 5
            hello_interval: 5
            dead_interval: 20
            retransmit_interval: 6
            transmit_delay: 2
            admin_state: disable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip ospf interface "val32"
    # ip ospf interface "val32" area 0.0.0.7
    # ip ospf interface "val32" priority 5
    # ip ospf interface "val32" hello-interval 5
    # ip ospf interface "val32" dead-interval 20
    # ip ospf interface "val32" retrans-interval 6
    # ip ospf interface "val32" transit-delay 2

    - name: Change the hello interval (the OSPF interface is disabled during the change)
      ale.aos8.aos8_ospf_interfaces:
        config:
          - name: val 31
            hello_interval: 5
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip ospf interface "val 31" admin-state disable
    # ip ospf interface "val 31" hello-interval 5
    # ip ospf interface "val 31" admin-state enable

    - name: Read the OSPF interfaces from the switch
      ale.aos8.aos8_ospf_interfaces:
        state: gathered

    - name: Make an interface match the task exactly (the options left out go back to their default value)
      ale.aos8.aos8_ospf_interfaces:
        config:
          - name: val32
            cost: 7
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # ip ospf interface "val32" transit-delay 1
    # ip ospf interface "val32" retrans-interval 5
    # ip ospf interface "val32" priority 1
    # ip ospf interface "val32" cost 7
    # ip ospf interface "val32" hello-interval 10
    # ip ospf interface "val32" dead-interval 40

    - name: Change the type of the network
      ale.aos8.aos8_ospf_interfaces:
        config:
          - name: val32
            network: non-broadcast
          - name: red33
            vrf: RED
            network: point-to-multipoint
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip ospf interface "val32" type non-broadcast
    # vrf RED ip ospf interface "red33" type point-to-multipoint

    - name: Keep only one OSPF interface (every other one is removed)
      ale.aos8.aos8_ospf_interfaces:
        config:
          - name: val 31
            bfd: false
            admin_state: enable
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip ospf interface "val32"
    # vrf RED no ip ospf interface "red33"
    # ip ospf interface "val 31" bfd-state disable
    # ip ospf interface "val 31" type broadcast
    # ip ospf interface "val 31" cost 1

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_ospf_interfaces:
        config:
          - name: users
            vrf: BLUE
            area_id: '1'
            hello_interval: 3
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf BLUE ip ospf interface "users"
    # - vrf BLUE ip ospf interface "users" area 0.0.0.1
    # - vrf BLUE ip ospf interface "users" hello-interval 3

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ospf_interfaces:
        running_config: "ip ospf interface \"t20\"\nip ospf interface \"t20\" area 0.0.0.0\nip ospf interface\
          \ \"t20\" admin-state enable \n"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - name: t20
    #   area_id: 0.0.0.0
    #   admin_state: enable

    - name: Remove an interface from OSPF
      ale.aos8.aos8_ospf_interfaces:
        config:
          - name: val 31
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip ospf interface "val 31"

    - name: Remove every interface from OSPF
      ale.aos8.aos8_ospf_interfaces:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip ospf interface "val32"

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip ospf interface \"val 31\"", "ip ospf interface \"val 31\" area 0.0.0.0", "ip ospf interface \"val 31\" type point-to-point", "ip ospf interface \"val 31\" cost 10", "ip ospf interface \"val 31\" bfd-state enable", "ip ospf interface \"val 31\" admin-state enable", "vrf RED ip ospf interface \"red33\"", "vrf RED ip ospf interface \"red33\" area 0.0.0.0", "vrf RED ip ospf interface \"red33\" admin-state enable"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"admin_state": "enable", "area_id": "0.0.0.0", "name": "t20"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf BLUE ip ospf interface \"users\"", "vrf BLUE ip ospf interface \"users\" area 0.0.0.1", "vrf BLUE ip ospf interface \"users\" hello-interval 3"]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
