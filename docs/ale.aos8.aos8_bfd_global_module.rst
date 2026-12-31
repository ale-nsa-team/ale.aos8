.. _ale.aos8.aos8_bfd_global_module:

ale.aos8.aos8_bfd_global
************************

**Resource module to configure BFD on the switch**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the timers and the administrative state of BFD on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8, in the default VRF and in other VRFs.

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
     - dict
     -
     - The configuration of BFD.
   * - – ``admin_state``
     - str
     - ``enable``, ``disable``
     - Administrative state of BFD. The default value is ``disable``.
   * - – ``echo_interval``
     - int
     -
     - Time between two echo packets, in milliseconds, from 100 to 999. The default value is 300.
   * - – ``multiplier``
     - int
     -
     - Number of lost packets after which a session is down, from 3 to 255. The default value is 3.
   * - – ``receive``
     - int
     -
     - Shortest time between two control packets received, in milliseconds, from 100 to 999. The default value is 300.
   * - – ``transmit``
     - int
     -
     - Shortest time between two control packets sent, in milliseconds, from 100 to 999. The default value is 300.
   * - – ``vrfs``
     - list / elements=dict
     -
     - BFD in other VRFs.
   * - – – ``admin_state``
     - str
     - ``enable``, ``disable``
     - Administrative state of BFD in the VRF. The default value is ``disable``.
   * - – – ``vrf``
     - str / **required**
     -
     - Name of the VRF.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot bfd`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes BFD match the task exactly, in the VRFs of the task. The options that are left out go back to their default value. ``overridden`` does the same, and disables BFD in the VRFs that are not in the task. ``deleted`` disables BFD and puts every option back to its default value, in every VRF. With ``config``, only in the VRFs of the task. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- AOS changes the timers only while BFD is disabled. The module does not stop the sessions by itself: give ``config.admin_state=disable`` with the change, then enable BFD again.
- The timers are the default ones of the interfaces. ``ale.aos8.aos8_bfd_interfaces`` changes them for one interface.

Examples
--------

.. code-block:: yaml

    - name: Set the timers of BFD and enable it, in the default VRF and in another one
      ale.aos8.aos8_bfd_global:
        config:
          transmit: 200
          receive: 250
          multiplier: 5
          echo_interval: 400
          admin_state: enable
          vrfs:
            - vrf: RED
              admin_state: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bfd transmit 200
    # ip bfd receive 250
    # ip bfd multiplier 5
    # ip bfd echo-interval 400
    # ip bfd admin-state enable
    # vrf RED ip bfd admin-state enable

    - name: Change a timer (BFD is disabled first)
      ale.aos8.aos8_bfd_global:
        config:
          transmit: 350
          admin_state: disable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bfd admin-state disable
    # ip bfd transmit 350

    - name: Read the configuration of BFD from the switch
      ale.aos8.aos8_bfd_global:
        state: gathered

    - name: Make BFD match the task exactly in the default VRF
      ale.aos8.aos8_bfd_global:
        config:
          receive: 250
          admin_state: enable
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # ip bfd echo-interval 300
    # ip bfd multiplier 3
    # ip bfd transmit 300
    # ip bfd admin-state enable

    - name: Keep only this configuration of BFD, in every VRF
      ale.aos8.aos8_bfd_global:
        config:
          receive: 250
          admin_state: enable
        state: overridden

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip bfd admin-state disable

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_bfd_global:
        config:
          transmit: 100
          vrfs:
            - vrf: BLUE
              admin_state: enable
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip bfd transmit 100
    # - vrf BLUE ip bfd admin-state enable

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_bfd_global:
        running_config: |
          ip bfd interface "t20" transmit 200
          ip bfd transmit 400
          ip bfd admin-state enable
        state: parsed

    # Value returned as parsed
    # ------------------------
    # transmit: 400
    # admin_state: enable

    - name: Disable BFD in one VRF (the default VRF does not change)
      ale.aos8.aos8_bfd_global:
        config:
          vrfs:
            - vrf: RED
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip bfd admin-state disable

    - name: Put every option of BFD back to its default value
      ale.aos8.aos8_bfd_global:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # ip bfd admin-state disable
    # ip bfd receive 300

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
     - dict
     - when the module changed the switch
     - The configuration found on the switch after the module ran.
   * - ``before``
     - dict
     - when ``state`` is ``merged`` or ``replaced`` or ``overridden`` or ``deleted``
     - The configuration found on the switch before the module ran.
   * - ``commands``
     - list
     - when ``state`` is ``merged`` or ``replaced`` or ``overridden`` or ``deleted``
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip bfd transmit 200", "ip bfd receive 250", "ip bfd multiplier 5", "ip bfd echo-interval 400", "ip bfd admin-state enable", "vrf RED ip bfd admin-state enable"]``
   * - ``gathered``
     - dict
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - dict
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``{"admin_state": "enable", "transmit": 400}``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["ip bfd transmit 100", "vrf BLUE ip bfd admin-state enable"]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
