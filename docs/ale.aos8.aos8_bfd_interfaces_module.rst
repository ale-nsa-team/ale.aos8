.. _ale.aos8.aos8_bfd_interfaces_module:

ale.aos8.aos8_bfd_interfaces
****************************

**Resource module to configure BFD interfaces**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the BFD interfaces, with all their options, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of BFD interfaces.
   * - – ``admin_state``
     - str
     - ``enable``, ``disable``
     - Administrative state of the BFD interface. The default value is ``disable``.
   * - – ``echo_interval``
     - int
     -
     - Time between two echo packets, in milliseconds, from 100 to 999.
   * - – ``multiplier``
     - int
     -
     - Number of lost packets after which the session is down, from 3 to 255.
   * - – ``name``
     - str / **required**
     -
     - Name of the IP interface. It is case sensitive and can contain spaces.
   * - – ``receive``
     - int
     -
     - Shortest time between two control packets received, in milliseconds, from 100 to 999.
   * - – ``transmit``
     - int
     -
     - Shortest time between two control packets sent, in milliseconds, from 100 to 999.
   * - – ``vrf``
     - str
     -
     - Name of the VRF. The default VRF is used when it is left out.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot bfd`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given entry match the task exactly. Attributes that are left out go back to their default value. ``overridden`` makes the whole resource match the task. BFD interfaces found on the switch that are not in the task are removed from BFD, in every VRF. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The IP interface must exist.
- AOS changes the timers only while the interface is disabled. The module disables it, makes the change and enables it again.
- The default timers of an interface are the ones that ``ale.aos8.aos8_bfd_global`` sets for the switch.
- Removing an interface from BFD removes its BFD options. The IP interface stays.

Examples
--------

.. code-block:: yaml

    - name: Configure BFD interfaces
      ale.aos8.aos8_bfd_interfaces:
        config:
          - name: val 31
            transmit: 200
            receive: 250
            multiplier: 5
            echo_interval: 400
            admin_state: enable
          - name: red33
            vrf: RED
            admin_state: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bfd interface "val 31"
    # ip bfd interface "val 31" transmit 200
    # ip bfd interface "val 31" receive 250
    # ip bfd interface "val 31" multiplier 5
    # ip bfd interface "val 31" echo-interval 400
    # ip bfd interface "val 31" admin-state enable
    # vrf RED ip bfd interface "red33"
    # vrf RED ip bfd interface "red33" admin-state enable

    - name: Give an existing interface and a new one in the same list
      ale.aos8.aos8_bfd_interfaces:
        config:
          - name: val 31
            transmit: 200
          - name: val32
            transmit: 300
            admin_state: disable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bfd interface "val32"

    - name: Change a timer (the interface is disabled during the change)
      ale.aos8.aos8_bfd_interfaces:
        config:
          - name: val 31
            transmit: 350
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bfd interface "val 31" admin-state disable
    # ip bfd interface "val 31" transmit 350
    # ip bfd interface "val 31" admin-state enable

    - name: Read the BFD interfaces from the switch
      ale.aos8.aos8_bfd_interfaces:
        state: gathered

    - name: Make an interface match the task exactly (the timers left out are the ones of the switch)
      ale.aos8.aos8_bfd_interfaces:
        config:
          - name: val 31
            receive: 250
            admin_state: enable
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # ip bfd interface "val 31" admin-state disable
    # ip bfd interface "val 31" transmit 300
    # ip bfd interface "val 31" multiplier 3
    # ip bfd interface "val 31" echo-interval 300
    # ip bfd interface "val 31" admin-state enable

    - name: Keep only one BFD interface (every other one is removed)
      ale.aos8.aos8_bfd_interfaces:
        config:
          - name: val32
            admin_state: enable
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip bfd interface "val 31"
    # vrf RED no ip bfd interface "red33"
    # ip bfd interface "val32" admin-state enable

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_bfd_interfaces:
        config:
          - name: users
            vrf: BLUE
            multiplier: 4
            admin_state: enable
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf BLUE ip bfd interface "users"
    # - vrf BLUE ip bfd interface "users" multiplier 4
    # - vrf BLUE ip bfd interface "users" admin-state enable

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_bfd_interfaces:
        running_config: "ip bfd interface \"t20\" \nip bfd interface \"t20\" transmit 200\nip bfd interface\
          \ \"t20\" admin-state enable\n"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - name: t20
    #   transmit: 200
    #   admin_state: enable

    - name: Remove an interface from BFD
      ale.aos8.aos8_bfd_interfaces:
        config:
          - name: val32
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip bfd interface "val32"

    - name: Remove every interface from BFD
      ale.aos8.aos8_bfd_interfaces:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip bfd interface "val 31"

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip bfd interface \"val 31\"", "ip bfd interface \"val 31\" transmit 200", "ip bfd interface \"val 31\" receive 250", "ip bfd interface \"val 31\" multiplier 5", "ip bfd interface \"val 31\" echo-interval 400", "ip bfd interface \"val 31\" admin-state enable", "vrf RED ip bfd interface \"red33\"", "vrf RED ip bfd interface \"red33\" admin-state enable"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"admin_state": "enable", "name": "t20", "transmit": 200}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf BLUE ip bfd interface \"users\"", "vrf BLUE ip bfd interface \"users\" multiplier 4", "vrf BLUE ip bfd interface \"users\" admin-state enable"]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
