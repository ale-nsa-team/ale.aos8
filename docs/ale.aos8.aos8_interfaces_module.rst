.. _ale.aos8.aos8_interfaces_module:

ale.aos8.aos8_interfaces
************************

**Resource module to configure the settings of ports**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the description, the administrative state, the speed and the frame size of ports on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of ports.
   * - – ``description``
     - str
     -
     - Description of the port, 64 characters at most.
   * - – ``duplex``
     - str
     - ``full``, ``half``, ``auto``
     - Duplex mode. The default value is ``auto``.
   * - – ``enabled``
     - bool
     -
     - Administrative state of the port. The default value is ``true``.
   * - – ``mtu``
     - int
     -
     - Highest size of an Ethernet frame, in bytes, from 1518 to 9216. The default value is ``9216``. This is not the size of an IP packet, which is ``ale.aos8.aos8_vlans#module:config[].mtu``.
   * - – ``name``
     - str / **required**
     -
     - Port, as in ``1/1/1``, or ``1/1/27A`` for a port that is split.
   * - – ``negotiate_auto``
     - bool
     -
     - Negotiation of the speed and of the duplex mode with the other device. The default value is ``true``. When it is ``false``, give the speed and the duplex mode too: AOS uses 100 in half duplex without them on a copper port.
   * - – ``speed``
     - str
     -
     - Speed in Mbps, as in ``1000``, ``10000`` or ``100000``. ``max 1000`` sets the highest speed of the negotiation. The default value is ``auto``. Some fiber ports have no ``auto``: to go back, give the speed of the port.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot interface`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given entry match the task exactly. Attributes that are left out go back to their default value. ``overridden`` makes every port of the switch match the task. The ports that are not in the task go back to their default values. ``deleted`` puts the given ports back to their default values. Without ``config``, this is done for every port. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- It manages physical ports only. A port cannot be created or removed, so ``deleted`` puts its settings back to their default value.
- With ``state=overridden``, and with ``state=deleted`` without a configuration, the ports that were disabled are enabled again.
- The values of ``config[].speed``, ``config[].duplex`` and ``config[].negotiate_auto`` depend on the type of the port. The module returns the answer of the switch when it refuses a value.
- AOS shows only the settings that do not have their default value. A port with no such setting is not in the gathered data.

Examples
--------

.. code-block:: yaml

    - name: Describe two ports and disable one
      ale.aos8.aos8_interfaces:
        config:
          - name: 1/1/20
            description: to spine 1
            enabled: true
          - name: 1/1/21
            description: not used
            enabled: false
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # interfaces port 1/1/20 alias "to spine 1"
    # interfaces port 1/1/21 alias "not used"
    # interfaces port 1/1/21 admin-state disable

    - name: Set the speed and the frame size of a port
      ale.aos8.aos8_interfaces:
        config:
          - name: 1/1/20
            negotiate_auto: false
            speed: '1000'
            duplex: full
            mtu: 1518
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # interfaces port 1/1/20 autoneg disable
    # interfaces port 1/1/20 duplex full
    # interfaces port 1/1/20 speed 1000
    # interfaces port 1/1/20 max-frame-size 1518

    - name: Read the settings of the ports from the switch
      ale.aos8.aos8_interfaces:
        state: gathered

    - name: Make a port match the task exactly
      ale.aos8.aos8_interfaces:
        config:
          - name: 1/1/20
            description: to spine 2
            duplex: auto
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # interfaces port 1/1/20 alias "to spine 2"
    # interfaces port 1/1/20 autoneg enable
    # interfaces port 1/1/20 max-frame-size 9216

    - name: Keep only these settings on the switch (every other port goes back to its default values)
      ale.aos8.aos8_interfaces:
        config:
          - name: 1/1/20
            description: to spine 2
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # interfaces port 1/1/21 alias ""
    # interfaces port 1/1/21 admin-state enable

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_interfaces:
        config:
          - name: 1/1/27A
            description: to leaf 3
            mtu: 9000
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - interfaces port 1/1/27A alias "to leaf 3"
    # - interfaces port 1/1/27A max-frame-size 9000

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_interfaces:
        running_config: |
          interfaces port 1/1/27A alias "to leaf 3"
          interfaces port 1/1/27A admin-state disable
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - name: 1/1/27A
    #   description: to leaf 3
    #   enabled: false

    - name: Put a port back to its default values
      ale.aos8.aos8_interfaces:
        config:
          - name: 1/1/20
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # interfaces port 1/1/20 alias ""

    - name: Put every port back to its default values
      ale.aos8.aos8_interfaces:
        state: deleted

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # interfaces port 1/1/21 admin-state enable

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["interfaces port 1/1/20 alias \"to spine 1\"", "interfaces port 1/1/21 alias \"not used\"", "interfaces port 1/1/21 admin-state disable"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"description": "to leaf 3", "enabled": false, "name": "1/1/27A"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["interfaces port 1/1/27A alias \"to leaf 3\"", "interfaces port 1/1/27A max-frame-size 9000"]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
