.. _ale.aos8.aos8_lag_interfaces_module:

ale.aos8.aos8_lag_interfaces
****************************

**Resource module to configure link aggregates and their ports**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages link aggregates, static or with LACP, and the ports that belong to them, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of link aggregates.
   * - – ``actor_admin_key``
     - int
     -
     - Administrative key, from 1 to 65535, for ``lacp``. A port joins the link aggregate that has the same key, so it is needed when ``config[].members`` is given.
   * - – ``actor_system_id``
     - str
     -
     - MAC address used as system ID of this switch, for ``lacp``.
   * - – ``actor_system_priority``
     - int
     -
     - System priority of this switch, for ``lacp``.
   * - – ``admin_state``
     - str
     - ``enable``, ``disable``
     - Administrative state. The default value is ``enable``.
   * - – ``agg_id``
     - int / **required**
     -
     - Number of the link aggregate.
   * - – ``hash``
     - str
     - ``source-mac``, ``destination-mac``, ``source-and-destination-mac``, ``source-ip``, ``destination-ip``, ``source-and-destination-ip``, ``tunnel-protocol``
     - How the traffic is shared between the ports. The default value is ``source-and-destination-ip``.
   * - – ``members``
     - list / elements=dict
     -
     - The ports of the link aggregate. With ``state=merged``, the ones already in it stay. A port that is in another link aggregate moves.
   * - – – ``member``
     - str / **required**
     -
     - Port, as in ``1/1/1``.
   * - – ``name``
     - str
     -
     - Name of the link aggregate.
   * - – ``partner_admin_key``
     - int
     -
     - Administrative key of the remote system, for ``lacp``.
   * - – ``partner_system_id``
     - str
     -
     - MAC address of the remote system, for ``lacp``.
   * - – ``partner_system_priority``
     - int
     -
     - System priority of the remote system, for ``lacp``.
   * - – ``size``
     - int
     -
     - Highest number of ports. It is needed to create a link aggregate.
   * - – ``type``
     - str
     - ``static``, ``lacp``
     - ``lacp`` for a dynamic link aggregate. It is needed to create one.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot linkagg`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given link aggregate match the task exactly. Ports that are not in the task leave it, and options that are left out are removed or go back to their default value. ``overridden`` does the same, and removes the link aggregates that are not in the task. ``deleted`` takes the ports out of the given link aggregates and removes them. Without ``config``, every link aggregate is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- AOS cannot change the size or the type of a link aggregate. The module removes the link aggregate and creates it again with its ports. Check the VLANs, router ports and services that use it.
- AOS refuses a port that has other configuration, such as a tagged VLAN.
- ``ale.aos8.aos8_lacp_interfaces`` manages the LACP options of the ports.

Examples
--------

.. code-block:: yaml

    - name: Create a static link aggregate and an LACP one with their ports
      ale.aos8.aos8_lag_interfaces:
        config:
          - agg_id: 40
            members:
              - member: 1/1/5
              - member: 1/1/6
            type: static
            size: 4
            name: to rack 1
            hash: source-mac
          - agg_id: 41
            members:
              - member: 1/1/7
            type: lacp
            size: 2
            actor_admin_key: 41
            actor_system_priority: 100
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # linkagg static agg 40 size 4 hash source-mac
    # linkagg static agg 40 name "to rack 1"
    # linkagg lacp agg 41 size 2 actor admin-key 41 actor system-priority 100
    # linkagg static port 1/1/5 agg 40
    # linkagg static port 1/1/6 agg 40
    # linkagg lacp port 1/1/7 actor admin-key 41

    - name: Add a port and change an option
      ale.aos8.aos8_lag_interfaces:
        config:
          - agg_id: 40
            members:
              - member: 1/1/5
          - agg_id: 41
            members:
              - member: 1/1/8
            hash: destination-ip
            partner_system_priority: 55
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # linkagg lacp agg 41 partner system-priority 55
    # linkagg lacp agg 41 hash destination-ip
    # linkagg lacp port 1/1/8 actor admin-key 41

    - name: Move a port from one link aggregate to the other
      ale.aos8.aos8_lag_interfaces:
        config:
          - agg_id: 41
            members:
              - member: 1/1/6
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # no linkagg static port 1/1/6
    # linkagg lacp port 1/1/6 actor admin-key 41

    - name: Read the link aggregates from the switch
      ale.aos8.aos8_lag_interfaces:
        state: gathered

    - name: Make a link aggregate match the task exactly
      ale.aos8.aos8_lag_interfaces:
        config:
          - agg_id: 41
            members:
              - member: 1/1/7
            type: lacp
            size: 2
            actor_admin_key: 41
        state: replaced

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no linkagg lacp port 1/1/6
    # no linkagg lacp port 1/1/8
    # no linkagg lacp agg 41 actor system-priority
    # linkagg lacp agg 41 hash source-and-destination-ip

    - name: Change the size (the link aggregate is created again with its ports)
      ale.aos8.aos8_lag_interfaces:
        config:
          - agg_id: 40
            size: 8
            admin_state: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # no linkagg static port 1/1/5
    # no linkagg static agg 40
    # linkagg static agg 40 size 8 hash source-mac admin-state enable
    # linkagg static agg 40 name "to rack 1"
    # linkagg static port 1/1/5 agg 40

    - name: Keep only one link aggregate (every other one is removed)
      ale.aos8.aos8_lag_interfaces:
        config:
          - agg_id: 41
            members:
              - member: 1/1/7
            type: lacp
            size: 2
            actor_admin_key: 41
            admin_state: disable
            actor_system_id: 00:20:da:81:d5:b0
            partner_system_id: 00:20:da:81:d5:b1
            partner_admin_key: 3
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no linkagg static port 1/1/5
    # no linkagg static agg 40
    # linkagg lacp agg 41 admin-state disable
    # linkagg lacp agg 41 partner admin-key 3

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_lag_interfaces:
        config:
          - agg_id: 10
            members:
              - member: 1/1/1
            type: lacp
            size: 2
            actor_admin_key: 10
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - linkagg lacp agg 10 size 2 actor admin-key 10
    # - linkagg lacp port 1/1/1 actor admin-key 10

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_lag_interfaces:
        running_config: "linkagg static agg 10 size 4 admin-state enable \nlinkagg static port 1/1/5 agg\
          \ 10\n"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - agg_id: 10
    #   members:
    #     - member: 1/1/5
    #   type: static
    #   size: 4
    #   admin_state: enable

    - name: Remove a link aggregate
      ale.aos8.aos8_lag_interfaces:
        config:
          - agg_id: 41
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no linkagg lacp port 1/1/7
    # no linkagg lacp agg 41

    - name: Remove every link aggregate
      ale.aos8.aos8_lag_interfaces:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no linkagg static agg 42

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["linkagg static agg 40 size 4 hash source-mac", "linkagg static agg 40 name \"to rack 1\"", "linkagg lacp agg 41 size 2 actor admin-key 41 actor system-priority 100", "linkagg static port 1/1/5 agg 40", "linkagg static port 1/1/6 agg 40", "linkagg lacp port 1/1/7 actor admin-key 41"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"admin_state": "enable", "agg_id": 10, "members": [{"member": "1/1/5"}], "size": 4, "type": "static"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["linkagg lacp agg 10 size 2 actor admin-key 10", "linkagg lacp port 1/1/1 actor admin-key 10"]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
