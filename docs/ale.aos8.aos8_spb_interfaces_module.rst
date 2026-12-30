.. _ale.aos8.aos8_spb_interfaces_module:

ale.aos8.aos8_spb_interfaces
****************************

**Resource module to configure the SPB interfaces**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module enables SPB on ports and link aggregates, and manages their ISIS-SPB settings, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of ports and link aggregates. The port alone is enough to enable SPB.
   * - – ``admin_state``
     - str
     - ``enable``, ``disable``
     - Administrative state of SPB on the interface. The default value is ``enable``.
   * - – ``agg_id``
     - int
     -
     - Number of the link aggregate.
   * - – ``hello_interval``
     - int
     -
     - Time between two hello messages, in seconds, from 1 to 20000. The default value is ``9``.
   * - – ``hello_multiplier``
     - int
     -
     - Number of hello messages that can be lost before the neighbor is down, from 2 to 100. The default value is ``3``.
   * - – ``metric``
     - int
     -
     - Cost of the link, from 1 to 16777214. The default value is ``10``.
   * - – ``port``
     - str
     -
     - Port, for example ``1/1/1``, or a range of ports, for example ``1/1/1-3``. Each entry has either ``config[].port`` or ``config[].agg_id``.
   * - – ``priority``
     - int
     -
     - Priority in the choice of the designated switch of a multi-access link, from 0 to 127. The default value is ``64``.
   * - – ``type``
     - str
     - ``p2p``, ``multi-access``
     - Type of the link. The default value is ``p2p``. With ``multi-access``, AOS accepts a limited number of characters for the settings of an interface. The module refuses more.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot spb-isis`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given interface match the task exactly. Settings that are left out go back to their default value. ``overridden`` does the same, and removes SPB from the interfaces that are not in the task. ``deleted`` removes SPB from the given interfaces. Without ``config``, it is removed from every interface. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- ``overridden`` and ``deleted`` can cut the switch from the fabric. Run them from a management network that does not use the fabric.
- A link aggregate must exist. ``ale.aos8.aos8_lag_interfaces`` creates it. AOS refuses to remove it while it is an SPB interface.
- AOS refuses SPB on a service access port and on a port that is a member of a link aggregate.
- ``ale.aos8.aos8_spb_global`` manages the B-VLANs and the protocol.

Examples
--------

.. code-block:: yaml

    - name: Enable SPB on the fabric links
      ale.aos8.aos8_spb_interfaces:
        config:
          - port: 1/1/21
          - port: 1/1/22-23
          - agg_id: 41
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # spb isis interface port 1/1/21
    # spb isis interface port 1/1/22
    # spb isis interface port 1/1/23
    # spb isis interface linkagg 41

    - name: Give settings to two links
      ale.aos8.aos8_spb_interfaces:
        config:
          - port: 1/1/22
            metric: 100
            hello_interval: 5
            hello_multiplier: 4
          - agg_id: 41
            metric: 50
            admin_state: disable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # spb isis interface port 1/1/22 metric 100 hello-interval 5 hello-multiplier 4
    # spb isis interface linkagg 41 metric 50 admin-state disable

    - name: Use a link with several switches
      ale.aos8.aos8_spb_interfaces:
        config:
          - port: 1/1/23
            type: multi-access
            priority: 70
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # spb isis interface port 1/1/23 priority 70 type multi-access

    - name: Read the configuration from the switch
      ale.aos8.aos8_spb_interfaces:
        state: gathered

    - name: Make a link match the task exactly
      ale.aos8.aos8_spb_interfaces:
        config:
          - port: 1/1/22
            metric: 20
          - port: 1/1/23
            type: p2p
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # spb isis interface port 1/1/22 metric 20 hello-interval 9 hello-multiplier 3
    # spb isis interface port 1/1/23 priority 64 type p2p

    - name: Keep SPB only on these links
      ale.aos8.aos8_spb_interfaces:
        config:
          - port: 1/1/21
            admin_state: enable
          - port: 1/1/22
          - port: 1/1/24
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # spb isis interface port 1/1/22 metric 10
    # spb isis interface port 1/1/24
    # no spb isis interface port 1/1/23
    # no spb isis interface linkagg 41

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_spb_interfaces:
        config:
          - port: 1/1/1
          - agg_id: 10
            metric: 100
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - spb isis interface port 1/1/1
    # - spb isis interface linkagg 10 metric 100

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_spb_interfaces:
        running_config: |
          spb isis interface port 1/1/1-2
          spb isis interface port 1/1/3 metric 100 admin-state disable
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - port: 1/1/1
    # - port: 1/1/2
    # - port: 1/1/3
    #   metric: 100
    #   admin_state: disable

    - name: Remove SPB from a link
      ale.aos8.aos8_spb_interfaces:
        config:
          - port: 1/1/24
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no spb isis interface port 1/1/24

    - name: Remove SPB from every link
      ale.aos8.aos8_spb_interfaces:
        state: deleted

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no spb isis interface port 1/1/21
    # no spb isis interface port 1/1/22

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["spb isis interface port 1/1/21", "spb isis interface port 1/1/22", "spb isis interface port 1/1/23", "spb isis interface linkagg 41"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"port": "1/1/1"}, {"port": "1/1/2"}, {"admin_state": "disable", "metric": 100, "port": "1/1/3"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["spb isis interface port 1/1/1", "spb isis interface linkagg 10 metric 100"]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
