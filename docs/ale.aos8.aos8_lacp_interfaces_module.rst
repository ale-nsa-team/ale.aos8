.. _ale.aos8.aos8_lacp_interfaces_module:

ale.aos8.aos8_lacp_interfaces
*****************************

**Resource module to configure the LACP options of ports**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the LACP options of the ports of dynamic link aggregates on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
   * - – ``mode``
     - str
     - ``active``, ``passive``
     - ``active`` sends LACP packets first, ``passive`` only answers. The default value is ``active``.
   * - – ``name``
     - str / **required**
     -
     - Port, as in ``1/1/1``.
   * - – ``partner``
     - dict
     -
     - The remote port, when it does not use LACP.
   * - – – ``key``
     - int
     -
     - Administrative key of the remote port.
   * - – – ``port``
     - int
     -
     - Number of the remote port.
   * - – – ``port_priority``
     - int
     -
     - Priority of the remote port.
   * - – – ``system_address``
     - str
     -
     - MAC address of the remote system.
   * - – – ``system_priority``
     - int
     -
     - System priority of the remote system.
   * - – ``port_priority``
     - int
     -
     - Priority of the port.
   * - – ``rate``
     - str
     - ``fast``, ``normal``
     - ``fast`` asks the partner for a packet every second, ``normal`` every 30 seconds. The default value is ``fast``.
   * - – ``system``
     - dict
     -
     - This switch, as the partner sees it on the port.
   * - – – ``address``
     - str
     -
     - MAC address used as system ID.
   * - – – ``priority``
     - int
     -
     - System priority.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot linkagg`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given entry match the task exactly. Attributes that are left out go back to their default value. ``overridden`` makes the whole resource match the task. The LACP ports that are not in the task go back to the default values. ``deleted`` puts the options of the given ports back to their default value. Without ``config``, this is done for every LACP port. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The port must be in LACP. ``ale.aos8.aos8_lag_interfaces`` puts it in a link aggregate and gives it its key. This module never takes a port out of its link aggregate.
- AOS cannot change the key of the partner. The module takes the port out of LACP and puts it back with all its options, which interrupts its traffic.

Examples
--------

.. code-block:: yaml

    - name: Set the LACP options of ports
      ale.aos8.aos8_lacp_interfaces:
        config:
          - name: 1/1/5
            port_priority: 50
          - name: 1/1/6
            rate: normal
            system:
              priority: 65
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # linkagg lacp port 1/1/5 actor port-priority 50
    # linkagg lacp port 1/1/6 actor system-priority 65
    # no linkagg lacp port 1/1/6 actor admin-state timeout

    - name: Describe a partner that does not use LACP (the port is put in LACP again)
      ale.aos8.aos8_lacp_interfaces:
        config:
          - name: 1/1/7
            port_priority: 100
            mode: passive
            rate: normal
            system:
              priority: 65
              address: 00:20:da:81:d5:b0
            partner:
              system_address: 00:20:da:81:d5:b1
              system_priority: 66
              key: 7
              port: 9
              port_priority: 101
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # no linkagg lacp port 1/1/7
    # linkagg lacp port 1/1/7 actor admin-key 40
    # linkagg lacp port 1/1/7 actor system-id 00:20:da:81:d5:b0
    # linkagg lacp port 1/1/7 actor system-priority 65
    # linkagg lacp port 1/1/7 actor port-priority 100
    # linkagg lacp port 1/1/7 partner admin-system-id 00:20:da:81:d5:b1
    # linkagg lacp port 1/1/7 partner admin-key 7
    # linkagg lacp port 1/1/7 partner admin-system-priority 66
    # linkagg lacp port 1/1/7 partner admin-port 9
    # linkagg lacp port 1/1/7 partner admin-port-priority 101
    # no linkagg lacp port 1/1/7 actor admin-state active timeout

    - name: Read the LACP options from the switch
      ale.aos8.aos8_lacp_interfaces:
        state: gathered

    - name: Make a port match the task exactly (the options left out go back to their default value)
      ale.aos8.aos8_lacp_interfaces:
        config:
          - name: 1/1/6
            port_priority: 60
        state: replaced

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no linkagg lacp port 1/1/6 actor system-priority
    # linkagg lacp port 1/1/6 actor port-priority 60
    # linkagg lacp port 1/1/6 actor admin-state active timeout aggregate

    - name: Keep the options of one port only
      ale.aos8.aos8_lacp_interfaces:
        config:
          - name: 1/1/6
            port_priority: 60
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no linkagg lacp port 1/1/5 actor port-priority
    # no linkagg lacp port 1/1/7
    # linkagg lacp port 1/1/7 actor admin-key 40

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_lacp_interfaces:
        config:
          - name: 1/1/1
            mode: passive
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - no linkagg lacp port 1/1/1 actor admin-state active

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_lacp_interfaces:
        running_config: "linkagg lacp port 1/1/1 actor admin-key 5\nlinkagg lacp port 1/1/1 actor port-priority\
          \ 9\nno linkagg lacp port 1/1/1 actor admin-state active \n"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - name: 1/1/1
    #   port_priority: 9
    #   mode: passive
    #   rate: fast

    - name: Put the options of a port back to their default value
      ale.aos8.aos8_lacp_interfaces:
        config:
          - name: 1/1/6
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no linkagg lacp port 1/1/6 actor port-priority

    - name: Put the options of every port back to their default value
      ale.aos8.aos8_lacp_interfaces:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no linkagg lacp port 1/1/5 actor port-priority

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["linkagg lacp port 1/1/5 actor port-priority 50", "linkagg lacp port 1/1/6 actor system-priority 65", "no linkagg lacp port 1/1/6 actor admin-state timeout"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"mode": "passive", "name": "1/1/1", "port_priority": 9, "rate": "fast"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["no linkagg lacp port 1/1/1 actor admin-state active"]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
