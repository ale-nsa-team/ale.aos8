.. _ale.aos8.aos8_linkagg_lacp_port_actor_admin_key_module:

ale.aos8.aos8_linkagg_lacp_port_actor_admin_key
***********************************************

**Resource module to configure LACP ports**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the ports of dynamic (LACP) link aggregates on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8. A port joins the link aggregate that has the same administrative key.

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
     - A list of LACP ports.
   * - – ``actor_admin_key``
     - int
     -
     - Administrative key, from 1 to 65535. It is needed for a new LACP port.
   * - – ``actor_admin_state``
     - list / elements=str
     - ``active``, ``timeout``, ``aggregate``, ``synchronize``, ``collect``, ``distribute``, ``default``, ``expire``, ``none``
     - States of the port sent to the remote system. The given list replaces the current one. ``none`` sets the default states, ``active``, ``timeout`` and ``aggregate``. The switch sets the other states itself, so they are accepted and ignored.
   * - – ``actor_port_priority``
     - int
     -
     - Priority of the port.
   * - – ``actor_system_id``
     - str
     -
     - MAC address used as system ID of this switch on the port.
   * - – ``actor_system_priority``
     - int
     -
     - System priority of this switch on the port.
   * - – ``partner_admin_key``
     - int
     -
     - Administrative key of the remote port.
   * - – ``partner_admin_port``
     - int
     -
     - Port number of the remote port.
   * - – ``partner_admin_port_priority``
     - int
     -
     - Priority of the remote port.
   * - – ``partner_admin_state``
     - list / elements=str
     - ``active``, ``timeout``, ``aggregate``, ``synchronize``, ``collect``, ``distribute``, ``default``, ``expire``, ``none``
     - States of the remote port. The given list replaces the current one. ``none`` sets the default state, ``aggregate``, which the partner always has. The switch sets ``collect``, ``distribute``, ``default`` and ``expire`` itself, so they are accepted and ignored.
   * - – ``partner_admin_system_id``
     - str
     -
     - MAC address of the remote system.
   * - – ``partner_admin_system_priority``
     - int
     -
     - System priority of the remote system.
   * - – ``port``
     - str / **required**
     -
     - Port, as in ``1/1/1``.
   * - – ``port_range_end``
     - str
     -
     - Last port of a range that starts with ``config[].port``, as in ``5`` for ports ``1/1/1`` to ``1/1/5``.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot linkagg`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given entry match the task exactly. Attributes that are left out go back to their default value. ``overridden`` makes the whole resource match the task. Entries found on the switch that are not in the task are removed. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_lacp_interfaces``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- AOS cannot change the administrative key of a port, or the one of its partner. The module removes the port from LACP and adds it again with all its attributes.
- AOS refuses a port that has other configuration, such as a tagged VLAN.

Examples
--------

.. code-block:: yaml

    - name: Put ports in LACP link aggregates
      ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
        config:
          - port: 1/1/5
            port_range_end: '6'
            actor_admin_key: 40
          - port: 1/1/7
            actor_admin_key: 41
            actor_admin_state:
              - active
              - aggregate
            actor_system_id: 00:20:da:81:d5:b0
            actor_system_priority: 65
            actor_port_priority: 100
            partner_admin_system_id: 00:20:da:81:d5:b1
            partner_admin_key: 7
            partner_admin_system_priority: 66
            partner_admin_state:
              - active
              - aggregate
            partner_admin_port: 7
            partner_admin_port_priority: 101
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # linkagg lacp port 1/1/5 actor admin-key 40
    # linkagg lacp port 1/1/6 actor admin-key 40
    # linkagg lacp port 1/1/7 actor admin-key 41
    # linkagg lacp port 1/1/7 actor system-id 00:20:da:81:d5:b0
    # linkagg lacp port 1/1/7 actor system-priority 65
    # linkagg lacp port 1/1/7 actor port-priority 100
    # linkagg lacp port 1/1/7 partner admin-system-id 00:20:da:81:d5:b1
    # linkagg lacp port 1/1/7 partner admin-key 7
    # linkagg lacp port 1/1/7 partner admin-system-priority 66
    # linkagg lacp port 1/1/7 partner admin-port 7
    # linkagg lacp port 1/1/7 partner admin-port-priority 101
    # no linkagg lacp port 1/1/7 actor admin-state timeout
    # linkagg lacp port 1/1/7 partner admin-state active aggregate

    - name: Give an existing port and a new one in the same list
      ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
        config:
          - port: 1/1/5
            actor_admin_key: 40
          - port: 1/1/8
            actor_admin_key: 41
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # linkagg lacp port 1/1/8 actor admin-key 41

    - name: Change the administrative key of a port (the port is added again)
      ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
        config:
          - port: 1/1/7
            actor_admin_key: 40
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
    # linkagg lacp port 1/1/7 partner admin-port 7
    # linkagg lacp port 1/1/7 partner admin-port-priority 101
    # no linkagg lacp port 1/1/7 actor admin-state timeout
    # linkagg lacp port 1/1/7 partner admin-state active aggregate

    - name: Change states and priorities of a port
      ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
        config:
          - port: 1/1/7
            actor_admin_state:
              - none
            actor_port_priority: 7
            partner_admin_state:
              - timeout
              - synchronize
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # linkagg lacp port 1/1/7 actor port-priority 7
    # linkagg lacp port 1/1/7 actor admin-state active timeout aggregate
    # linkagg lacp port 1/1/7 partner admin-state timeout aggregate synchronize

    - name: Leave two default states out
      ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
        config:
          - port: 1/1/8
            actor_admin_state:
              - aggregate
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # no linkagg lacp port 1/1/8 actor admin-state active timeout

    - name: Read the LACP ports from the switch
      ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
        state: gathered

    - name: Make a port match the task exactly
      ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
        config:
          - port: 1/1/7
            actor_admin_key: 40
            partner_admin_key: 7
        state: replaced

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no linkagg lacp port 1/1/7 actor system-id
    # no linkagg lacp port 1/1/7 partner admin-port
    # linkagg lacp port 1/1/7 partner admin-state aggregate

    - name: Keep only one LACP port (every other one is removed)
      ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
        config:
          - port: 1/1/5
            actor_admin_key: 40
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no linkagg lacp port 1/1/6
    # no linkagg lacp port 1/1/7
    # no linkagg lacp port 1/1/8

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
        config:
          - port: 1/1/1
            actor_admin_key: 5
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - linkagg lacp port 1/1/1 actor admin-key 5

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
        running_config: "linkagg lacp port 1/1/1 actor admin-key 5\nno linkagg lacp port 1/1/1 actor admin-state\
          \ active \nlinkagg lacp port 1/1/2 actor admin-key 6\n"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - port: 1/1/1
    #   actor_admin_key: 5
    #   actor_admin_state:
    #     - timeout
    #     - aggregate
    # - port: 1/1/2
    #   actor_admin_key: 6

    - name: Remove a port from LACP
      ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
        config:
          - port: 1/1/5
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no linkagg lacp port 1/1/5

    - name: Remove every port from LACP
      ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no linkagg lacp port 1/1/9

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["linkagg lacp port 1/1/5 actor admin-key 40", "linkagg lacp port 1/1/6 actor admin-key 40", "linkagg lacp port 1/1/7 actor admin-key 41", "linkagg lacp port 1/1/7 actor system-id 00:20:da:81:d5:b0", "linkagg lacp port 1/1/7 actor system-priority 65", "linkagg lacp port 1/1/7 actor port-priority 100", "linkagg lacp port 1/1/7 partner admin-system-id 00:20:da:81:d5:b1", "linkagg lacp port 1/1/7 partner admin-key 7", "linkagg lacp port 1/1/7 partner admin-system-priority 66", "linkagg lacp port 1/1/7 partner admin-port 7", "linkagg lacp port 1/1/7 partner admin-port-priority 101", "no linkagg lacp port 1/1/7 actor admin-state timeout", "linkagg lacp port 1/1/7 partner admin-state active aggregate"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"actor_admin_key": 5, "actor_admin_state": ["timeout", "aggregate"], "port": "1/1/1"}, {"actor_admin_key": 6, "port": "1/1/2"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["linkagg lacp port 1/1/1 actor admin-key 5"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
