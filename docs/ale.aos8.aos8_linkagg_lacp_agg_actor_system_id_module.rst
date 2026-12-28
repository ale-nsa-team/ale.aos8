.. _ale.aos8.aos8_linkagg_lacp_agg_actor_system_id_module:

ale.aos8.aos8_linkagg_lacp_agg_actor_system_id
**********************************************

**Resource module to configure the actor system ID of LACP link aggregates**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the actor system ID of LACP link aggregates on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of LACP link aggregates.
   * - – ``actor_system_id``
     - str
     -
     - MAC address used as system ID of this switch for the link aggregate. It is needed, except with ``state=deleted``.
   * - – ``agg_id``
     - int / **required**
     -
     - Number of the link aggregate.
   * - – ``agg_id_range_end``
     - int
     -
     - Last link aggregate of a range that starts with ``config[].agg_id``.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot linkagg`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` makes the whole resource match the task. The LACP link aggregates that are not in the task lose their actor system ID. ``deleted`` removes the actor system ID of the given LACP link aggregates. Without ``config``, this is done for every LACP link aggregate. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_lag_interfaces``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The link aggregate must exist. ``ale.aos8.aos8_linkagg_lacp_agg_size`` creates it, and can set the actor system ID too.

Examples
--------

.. code-block:: yaml

    - name: Set the actor system ID of a range of LACP link aggregates
      ale.aos8.aos8_linkagg_lacp_agg_actor_system_id:
        config:
          - agg_id: 40
            actor_system_id: 00:20:da:81:d5:c1
            agg_id_range_end: 41
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # linkagg lacp agg 40 actor system-id 00:20:da:81:d5:c1
    # linkagg lacp agg 41 actor system-id 00:20:da:81:d5:c1

    - name: Change one and set another one in the same list
      ale.aos8.aos8_linkagg_lacp_agg_actor_system_id:
        config:
          - agg_id: 40
            actor_system_id: 00:20:da:81:d5:c1
          - agg_id: 41
            actor_system_id: 00:20:da:81:d5:c2
          - agg_id: 42
            actor_system_id: 00:20:da:81:d5:c2
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # linkagg lacp agg 41 actor system-id 00:20:da:81:d5:c2
    # linkagg lacp agg 42 actor system-id 00:20:da:81:d5:c2

    - name: Read the actor system ID of the LACP link aggregates from the switch
      ale.aos8.aos8_linkagg_lacp_agg_actor_system_id:
        state: gathered

    - name: Change the actor system ID, replaced state
      ale.aos8.aos8_linkagg_lacp_agg_actor_system_id:
        config:
          - agg_id: 40
            actor_system_id: 00:20:da:81:d5:c2
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # linkagg lacp agg 40 actor system-id 00:20:da:81:d5:c2

    - name: Keep the actor system ID of one LACP link aggregate only
      ale.aos8.aos8_linkagg_lacp_agg_actor_system_id:
        config:
          - agg_id: 40
            actor_system_id: 00:20:da:81:d5:c1
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no linkagg lacp agg 41 actor system-id
    # no linkagg lacp agg 42 actor system-id
    # linkagg lacp agg 40 actor system-id 00:20:da:81:d5:c1

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_linkagg_lacp_agg_actor_system_id:
        config:
          - agg_id: 5
            actor_system_id: 00:20:da:81:d5:c1
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - linkagg lacp agg 5 actor system-id 00:20:da:81:d5:c1

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_linkagg_lacp_agg_actor_system_id:
        running_config: "linkagg lacp agg 5 size 2 admin-state enable \nlinkagg lacp agg 5 actor system-id\
          \ 00:20:da:81:d5:c1\n"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - agg_id: 5
    #   actor_system_id: 00:20:da:81:d5:c1

    - name: Remove the actor system ID of a LACP link aggregate
      ale.aos8.aos8_linkagg_lacp_agg_actor_system_id:
        config:
          - agg_id: 40
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no linkagg lacp agg 40 actor system-id

    - name: Remove the actor system ID of every LACP link aggregate
      ale.aos8.aos8_linkagg_lacp_agg_actor_system_id:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no linkagg lacp agg 41 actor system-id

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["linkagg lacp agg 40 actor system-id 00:20:da:81:d5:c1", "linkagg lacp agg 41 actor system-id 00:20:da:81:d5:c1"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"actor_system_id": "00:20:da:81:d5:c1", "agg_id": 5}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["linkagg lacp agg 5 actor system-id 00:20:da:81:d5:c1"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
