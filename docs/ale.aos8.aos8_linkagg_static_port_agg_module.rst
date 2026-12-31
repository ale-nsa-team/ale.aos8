.. _ale.aos8.aos8_linkagg_static_port_agg_module:

ale.aos8.aos8_linkagg_static_port_agg
*************************************

**Resource module to configure the ports of static link aggregates**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module puts ports in static link aggregates and removes them on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
   * - – ``agg_id``
     - int
     -
     - Static link aggregate of the port. It is needed, except with ``state=deleted``.
   * - – ``port``
     - str / **required**
     -
     - Port, as in ``1/1/1``.
   * - – ``port_range_end``
     - int
     -
     - Last port of a range that starts with ``config[].port``, as in ``5`` for ports ``1/1/1`` to ``1/1/5``.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot linkagg`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` makes the whole resource match the task. Ports found in a static link aggregate that are not in the task are removed from it. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_lag_interfaces``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The static link aggregate must exist. ``ale.aos8.aos8_linkagg_static_agg_size`` creates it.
- To move a port to another link aggregate, the module first removes it from the current one.
- AOS refuses a port that has other configuration, such as a tagged VLAN.

Examples
--------

.. code-block:: yaml

    - name: Put ports in static link aggregates
      ale.aos8.aos8_linkagg_static_port_agg:
        config:
          - port: 1/1/5
            port_range_end: 6
            agg_id: 40
          - port: 1/1/7
            agg_id: 41
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # linkagg static port 1/1/5 agg 40
    # linkagg static port 1/1/6 agg 40
    # linkagg static port 1/1/7 agg 41

    - name: Move a port to another static link aggregate
      ale.aos8.aos8_linkagg_static_port_agg:
        config:
          - port: 1/1/6
            agg_id: 41
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # no linkagg static port 1/1/6
    # linkagg static port 1/1/6 agg 41

    - name: Read the ports of static link aggregates from the switch
      ale.aos8.aos8_linkagg_static_port_agg:
        state: gathered

    - name: Keep only one port (every other one is removed from its static link aggregate)
      ale.aos8.aos8_linkagg_static_port_agg:
        config:
          - port: 1/1/5
            agg_id: 40
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no linkagg static port 1/1/6
    # no linkagg static port 1/1/7

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_linkagg_static_port_agg:
        config:
          - port: 1/1/1
            agg_id: 5
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - linkagg static port 1/1/1 agg 5

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_linkagg_static_port_agg:
        running_config: "linkagg static agg 3 size 2 admin-state enable \nlinkagg static port 1/1/1 agg\
          \ 3\n"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - port: 1/1/1
    #   agg_id: 3

    - name: Remove a port from its static link aggregate
      ale.aos8.aos8_linkagg_static_port_agg:
        config:
          - port: 1/1/5
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no linkagg static port 1/1/5

    - name: Remove every port from the static link aggregates
      ale.aos8.aos8_linkagg_static_port_agg:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no linkagg static port 1/1/9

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["linkagg static port 1/1/5 agg 40", "linkagg static port 1/1/6 agg 40", "linkagg static port 1/1/7 agg 41"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"agg_id": 3, "port": "1/1/1"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["linkagg static port 1/1/1 agg 5"]``

Authors
-------

- ALE AOS8 Ansible Collection Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
