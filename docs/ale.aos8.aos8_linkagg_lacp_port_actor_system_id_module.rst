.. _ale.aos8.aos8_linkagg_lacp_port_actor_system_id_module:

ale.aos8.aos8_linkagg_lacp_port_actor_system_id
***********************************************

**Resource module to configure the actor system ID of LACP ports**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the actor system ID of LACP ports on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
   * - – ``actor_system_id``
     - str
     -
     - MAC address used as system ID of this switch on the port. It is needed, except with ``state=deleted``.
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
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` makes the whole resource match the task. The ports that are not in the task lose their actor system ID. ``deleted`` removes the actor system ID of the given ports. Without ``config``, this is done for every port. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_lacp_interfaces``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The port must have an administrative key. ``ale.aos8.aos8_linkagg_lacp_port_actor_admin_key`` sets it.

Examples
--------

.. code-block:: yaml

    - name: Set the actor system ID of a range of ports
      ale.aos8.aos8_linkagg_lacp_port_actor_system_id:
        config:
          - port: 1/1/5
            actor_system_id: 00:20:da:81:d5:c1
            port_range_end: '6'
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # linkagg lacp port 1/1/5 actor system-id 00:20:da:81:d5:c1
    # linkagg lacp port 1/1/6 actor system-id 00:20:da:81:d5:c1

    - name: Change one and set another one in the same list
      ale.aos8.aos8_linkagg_lacp_port_actor_system_id:
        config:
          - port: 1/1/5
            actor_system_id: 00:20:da:81:d5:c1
          - port: 1/1/6
            actor_system_id: 00:20:da:81:d5:c2
          - port: 1/1/7
            actor_system_id: 00:20:da:81:d5:c2
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # linkagg lacp port 1/1/6 actor system-id 00:20:da:81:d5:c2
    # linkagg lacp port 1/1/7 actor system-id 00:20:da:81:d5:c2

    - name: Read the actor system ID of the ports from the switch
      ale.aos8.aos8_linkagg_lacp_port_actor_system_id:
        state: gathered

    - name: Change the actor system ID, replaced state
      ale.aos8.aos8_linkagg_lacp_port_actor_system_id:
        config:
          - port: 1/1/5
            actor_system_id: 00:20:da:81:d5:c2
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # linkagg lacp port 1/1/5 actor system-id 00:20:da:81:d5:c2

    - name: Keep the actor system ID of one port only
      ale.aos8.aos8_linkagg_lacp_port_actor_system_id:
        config:
          - port: 1/1/5
            actor_system_id: 00:20:da:81:d5:c1
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no linkagg lacp port 1/1/6 actor system-id
    # no linkagg lacp port 1/1/7 actor system-id
    # linkagg lacp port 1/1/5 actor system-id 00:20:da:81:d5:c1

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_linkagg_lacp_port_actor_system_id:
        config:
          - port: 1/1/1
            actor_system_id: 00:20:da:81:d5:c1
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - linkagg lacp port 1/1/1 actor system-id 00:20:da:81:d5:c1

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_linkagg_lacp_port_actor_system_id:
        running_config: |
          linkagg lacp port 1/1/1 actor admin-key 5
          linkagg lacp port 1/1/1 actor system-id 00:20:da:81:d5:c1
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - port: 1/1/1
    #   actor_system_id: 00:20:da:81:d5:c1

    - name: Remove the actor system ID of a port
      ale.aos8.aos8_linkagg_lacp_port_actor_system_id:
        config:
          - port: 1/1/5
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no linkagg lacp port 1/1/5 actor system-id

    - name: Remove the actor system ID of every port
      ale.aos8.aos8_linkagg_lacp_port_actor_system_id:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no linkagg lacp port 1/1/6 actor system-id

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["linkagg lacp port 1/1/5 actor system-id 00:20:da:81:d5:c1", "linkagg lacp port 1/1/6 actor system-id 00:20:da:81:d5:c1"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"actor_system_id": "00:20:da:81:d5:c1", "port": "1/1/1"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["linkagg lacp port 1/1/1 actor system-id 00:20:da:81:d5:c1"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
