.. _ale.aos8.aos8_linkagg_static_agg_size_module:

ale.aos8.aos8_linkagg_static_agg_size
*************************************

**Resource module to configure static link aggregates**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages static link aggregates on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of static link aggregates.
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
- AOS cannot change the size of a link aggregate. The module removes the link aggregate and creates it again. AOS refuses to remove it while ports are in it. ``ale.aos8.aos8_linkagg_static_port_agg`` manages the ports.
- Changing the hashing algorithm can interrupt the traffic for a short time.

Examples
--------

.. code-block:: yaml

    - name: Create static link aggregates
      ale.aos8.aos8_linkagg_static_agg_size:
        config:
          - agg_id: 40
            size: 2
            name: to core
          - agg_id: 41
            agg_id_range_end: 42
            size: 4
            hash: destination-mac
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # linkagg static agg 40 size 2
    # linkagg static agg 40 name "to core"
    # linkagg static agg 41 size 4 hash destination-mac
    # linkagg static agg 42 size 4 hash destination-mac

    - name: Change attributes of a static link aggregate
      ale.aos8.aos8_linkagg_static_agg_size:
        config:
          - agg_id: 40
            name: core
            admin_state: disable
            hash: source-mac
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # linkagg static agg 40 name "core"
    # linkagg static agg 40 hash source-mac
    # linkagg static agg 40 admin-state disable

    - name: Change the size of a static link aggregate without ports (it is created again)
      ale.aos8.aos8_linkagg_static_agg_size:
        config:
          - agg_id: 41
            size: 8
            hash: source-and-destination-mac
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # no linkagg static agg 41
    # linkagg static agg 41 size 8 hash source-and-destination-mac admin-state enable

    - name: Read the static link aggregates from the switch
      ale.aos8.aos8_linkagg_static_agg_size:
        state: gathered

    - name: Make a static link aggregate match the task exactly
      ale.aos8.aos8_linkagg_static_agg_size:
        config:
          - agg_id: 40
            size: 2
            admin_state: enable
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # no linkagg static agg 40 name
    # linkagg static agg 40 hash source-and-destination-ip
    # linkagg static agg 40 admin-state enable

    - name: Keep only two static link aggregates (every other one is removed)
      ale.aos8.aos8_linkagg_static_agg_size:
        config:
          - agg_id: 40
            size: 2
            hash: source-ip
          - agg_id: 42
            size: 4
            hash: destination-ip
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no linkagg static agg 41
    # no linkagg static agg 43
    # linkagg static agg 40 hash source-ip
    # linkagg static agg 42 hash destination-ip

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_linkagg_static_agg_size:
        config:
          - agg_id: 5
            size: 2
            admin_state: disable
            hash: source-and-destination-ip
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - linkagg static agg 5 size 2 hash source-and-destination-ip admin-state disable

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_linkagg_static_agg_size:
        running_config: "linkagg static agg 3 size 2 admin-state enable \nlinkagg static agg 3 name \"to\
          \ core\"\nlinkagg lacp agg 4 size 2 admin-state enable \n"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - agg_id: 3
    #   size: 2
    #   admin_state: enable
    #   name: to core

    - name: Remove a static link aggregate
      ale.aos8.aos8_linkagg_static_agg_size:
        config:
          - agg_id: 40
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no linkagg static agg 40

    - name: Remove every static link aggregate
      ale.aos8.aos8_linkagg_static_agg_size:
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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["linkagg static agg 40 size 2", "linkagg static agg 40 name \"to core\"", "linkagg static agg 41 size 4 hash destination-mac", "linkagg static agg 42 size 4 hash destination-mac"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"admin_state": "enable", "agg_id": 3, "name": "to core", "size": 2}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["linkagg static agg 5 size 2 hash source-and-destination-ip admin-state disable"]``

Authors
-------

- Ansible Network Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
