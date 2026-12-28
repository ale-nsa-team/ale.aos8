.. _ale.aos8.aos8_linkagg_lacp_agg_size_module:

ale.aos8.aos8_linkagg_lacp_agg_size
***********************************

**Resource module to configure LACP link aggregates**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages dynamic (LACP) link aggregates on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
   * - – ``actor_admin_key``
     - int
     -
     - Administrative key, from 1 to 65535. The ports with the same key join this link aggregate.
   * - – ``actor_system_id``
     - str
     -
     - MAC address used as system ID of this switch for the link aggregate.
   * - – ``actor_system_priority``
     - int
     -
     - System priority of this switch for the link aggregate.
   * - – ``admin_state``
     - str
     - ``enable``, ``disable``
     - Enables or disables the link aggregate. A new link aggregate is enabled.
   * - – ``agg_id``
     - int / **required**
     -
     - Number of the link aggregate.
   * - – ``agg_id_range_end``
     - int
     -
     - Last link aggregate of a range that starts with ``config[].agg_id``.
   * - – ``hash``
     - str
     - ``source-mac``, ``destination-mac``, ``source-and-destination-mac``, ``source-ip``, ``destination-ip``, ``source-and-destination-ip``, ``tunnel-protocol``
     - Hashing algorithm. The default one is ``source-and-destination-ip``.
   * - – ``multi_chassis_active``
     - bool
     -
     - AOS 8 does not support this option. The module fails when it is ``true``.
   * - – ``name``
     - str
     -
     - Name of the link aggregate. It can contain spaces.
   * - – ``partner_admin_key``
     - int
     -
     - Administrative key of the remote link aggregate.
   * - – ``partner_system_id``
     - str
     -
     - MAC address of the remote system.
   * - – ``partner_system_priority``
     - int
     -
     - System priority of the remote system.
   * - – ``size``
     - int
     -
     - Number of ports the link aggregate can have. It is needed to create a link aggregate.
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

- In new playbooks, prefer ``ale.aos8.aos8_lag_interfaces``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- AOS cannot change the size of a link aggregate. The module removes the link aggregate and creates it again with all its attributes, and shows a warning. AOS accepts this even when VLANs or router ports use the link aggregate.
- The ports join the link aggregate that has the same administrative key. ``ale.aos8.aos8_linkagg_lacp_port_actor_admin_key`` manages the ports.
- Changing the hashing algorithm can interrupt the traffic for a short time.

Examples
--------

.. code-block:: yaml

    - name: Create LACP link aggregates
      ale.aos8.aos8_linkagg_lacp_agg_size:
        config:
          - agg_id: 40
            size: 2
            actor_admin_key: 40
          - agg_id: 41
            size: 4
            name: core
            admin_state: enable
            actor_admin_key: 41
            actor_system_priority: 7
            actor_system_id: 00:20:da:81:d5:b0
            hash: tunnel-protocol
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # linkagg lacp agg 40 size 2 actor admin-key 40
    # linkagg lacp agg 41 size 4 name "core" admin-state enable actor admin-key 41 actor system-priority 7 actor system-id 00:20:da:81:d5:b0 hash tunnel-protocol

    - name: Describe the remote system of an LACP link aggregate
      ale.aos8.aos8_linkagg_lacp_agg_size:
        config:
          - agg_id: 41
            partner_system_id: 00:20:da:81:d5:b1
            partner_system_priority: 55
            partner_admin_key: 3
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # linkagg lacp agg 41 partner system-id 00:20:da:81:d5:b1
    # linkagg lacp agg 41 partner system-priority 55
    # linkagg lacp agg 41 partner admin-key 3

    - name: Give an existing link aggregate and a range of new ones in the same list
      ale.aos8.aos8_linkagg_lacp_agg_size:
        config:
          - agg_id: 40
            size: 2
            admin_state: enable
          - agg_id: 42
            agg_id_range_end: 43
            size: 2
            admin_state: disable
            hash: source-mac
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # linkagg lacp agg 42 size 2 admin-state disable hash source-mac
    # linkagg lacp agg 43 size 2 admin-state disable hash source-mac

    - name: Change attributes of an LACP link aggregate
      ale.aos8.aos8_linkagg_lacp_agg_size:
        config:
          - agg_id: 40
            name: uplink
            actor_admin_key: 140
            hash: destination-ip
            admin_state: disable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # linkagg lacp agg 40 name "uplink"
    # linkagg lacp agg 40 actor admin-key 140
    # linkagg lacp agg 40 hash destination-ip
    # linkagg lacp agg 40 admin-state disable

    - name: Change the size of an LACP link aggregate (it is created again)
      ale.aos8.aos8_linkagg_lacp_agg_size:
        config:
          - agg_id: 40
            size: 8
            hash: source-and-destination-mac
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # no linkagg lacp agg 40
    # linkagg lacp agg 40 size 8 name "uplink" admin-state disable actor admin-key 140 hash source-and-destination-mac

    - name: Read the LACP link aggregates from the switch
      ale.aos8.aos8_linkagg_lacp_agg_size:
        state: gathered

    - name: Make an LACP link aggregate match the task exactly
      ale.aos8.aos8_linkagg_lacp_agg_size:
        config:
          - agg_id: 41
            size: 4
            actor_admin_key: 41
            hash: source-ip
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # no linkagg lacp agg 41 name
    # no linkagg lacp agg 41 actor system-priority
    # no linkagg lacp agg 41 actor system-id
    # no linkagg lacp agg 41 partner system-id
    # no linkagg lacp agg 41 partner system-priority
    # no linkagg lacp agg 41 partner admin-key
    # linkagg lacp agg 41 hash source-ip

    - name: Keep only one LACP link aggregate (every other one is removed)
      ale.aos8.aos8_linkagg_lacp_agg_size:
        config:
          - agg_id: 41
            size: 4
            actor_admin_key: 41
            hash: source-and-destination-ip
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no linkagg lacp agg 40
    # no linkagg lacp agg 42
    # linkagg lacp agg 41 hash source-and-destination-ip

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_linkagg_lacp_agg_size:
        config:
          - agg_id: 5
            size: 2
            admin_state: enable
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - linkagg lacp agg 5 size 2 admin-state enable

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_linkagg_lacp_agg_size:
        running_config: "linkagg lacp agg 4 size 2 hash source-ip admin-state enable \nlinkagg lacp agg\
          \ 4 actor admin-key 4\nlinkagg static agg 5 size 2 admin-state enable \n"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - agg_id: 4
    #   size: 2
    #   hash: source-ip
    #   admin_state: enable
    #   actor_admin_key: 4

    - name: Remove an LACP link aggregate
      ale.aos8.aos8_linkagg_lacp_agg_size:
        config:
          - agg_id: 41
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no linkagg lacp agg 41

    - name: Remove every LACP link aggregate
      ale.aos8.aos8_linkagg_lacp_agg_size:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no linkagg lacp agg 44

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["linkagg lacp agg 40 size 2 actor admin-key 40", "linkagg lacp agg 41 size 4 name \"core\" admin-state enable actor admin-key 41 actor system-priority 7 actor system-id 00:20:da:81:d5:b0 hash tunnel-protocol"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"actor_admin_key": 4, "admin_state": "enable", "agg_id": 4, "hash": "source-ip", "size": 2}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["linkagg lacp agg 5 size 2 admin-state enable"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
