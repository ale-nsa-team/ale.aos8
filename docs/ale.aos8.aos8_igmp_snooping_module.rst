.. _ale.aos8.aos8_igmp_snooping_module:

ale.aos8.aos8_igmp_snooping
***************************

**Resource module to configure IGMP snooping**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages IGMP snooping, ``ip multicast`` in AOS, for the switch and for its VLANs, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - dict
     -
     - The configuration of IGMP snooping.
   * - – ``snooping``
     - bool
     -
     - IGMP snooping on the switch. The default value is ``false``.
   * - – ``vlans``
     - list / elements=dict
     -
     - The settings of VLANs.
   * - – – ``fast_leave``
     - bool
     -
     - Removes a group from a port as soon as a receiver leaves it, ``zapping`` in AOS.
   * - – – ``last_member_query_interval``
     - int
     -
     - Time to answer the query that follows a leave message, in seconds, from 1 to 6553. AOS uses ``1`` by default.
   * - – – ``proxy``
     - bool
     -
     - Answers the queries for the receivers, ``proxying`` in AOS.
   * - – – ``querier``
     - bool
     -
     - Sends IGMP queries. AOS does not send them by default.
   * - – – ``query_interval``
     - int
     -
     - Time between two queries, in seconds, from 1 to 65535. AOS uses ``125`` by default.
   * - – – ``query_max_response_time``
     - int
     -
     - Time to answer a query, in seconds, from 1 to 6553. AOS uses ``10`` by default.
   * - – – ``robustness_variable``
     - int
     -
     - Number of times that a message is sent to compensate for losses, from 1 to 7. AOS uses ``2`` by default.
   * - – – ``snooping``
     - bool
     -
     - IGMP snooping on the VLAN.
   * - – – ``version``
     - int
     - ``1``, ``2``, ``3``
     - IGMP version. AOS uses ``2`` by default.
   * - – – ``vlan_id``
     - int / **required**
     -
     - ID of the VLAN.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot ipms`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given VLAN match the task exactly. Its settings that are left out are removed. ``overridden`` does the same, and removes the settings of the switch and of the VLANs that are not in the task. ``deleted`` removes the settings of the given VLANs, and the one of the switch when ``config.snooping`` is given. Without ``config``, every setting is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- A setting of a VLAN is used instead of the setting of the switch, also when it is ``false``. A VLAN without a setting has the one of the switch.
- The VLAN must exist. AOS removes its settings with it.
- It manages the VLANs only. ``ale.aos8.aos8_service_igmp_mld_proxy`` manages the IGMP proxy of a service.
- AOS has the times to answer in tenths of a second. The module returns a value that is not a whole number of seconds rounded down.

Examples
--------

.. code-block:: yaml

    - name: Enable IGMP snooping, with a querier in one VLAN and not in another VLAN
      ale.aos8.aos8_igmp_snooping:
        config:
          snooping: true
          vlans:
            - vlan_id: 31
              querier: true
            - vlan_id: 32
              snooping: false
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip multicast admin-state enable
    # ip multicast vlan 31 querying enable
    # ip multicast vlan 32 admin-state disable

    - name: Give every setting to a VLAN
      ale.aos8.aos8_igmp_snooping:
        config:
          vlans:
            - vlan_id: 31
              snooping: true
              version: 3
              querier: true
              fast_leave: true
              proxy: true
              query_interval: 60
              query_max_response_time: 5
              last_member_query_interval: 2
              robustness_variable: 3
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip multicast vlan 31 admin-state enable
    # ip multicast vlan 31 version 3
    # ip multicast vlan 31 zapping enable
    # ip multicast vlan 31 proxying enable
    # ip multicast vlan 31 query-interval 60
    # ip multicast vlan 31 query-response-interval 50
    # ip multicast vlan 31 last-member-query-interval 20
    # ip multicast vlan 31 robustness 3

    - name: Read the configuration from the switch
      ale.aos8.aos8_igmp_snooping:
        state: gathered

    - name: Make a VLAN match the task exactly
      ale.aos8.aos8_igmp_snooping:
        config:
          vlans:
            - vlan_id: 31
              version: 2
              querier: false
              fast_leave: false
              proxy: false
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # no ip multicast vlan 31 admin-state
    # ip multicast vlan 31 version 2
    # ip multicast vlan 31 querying disable
    # ip multicast vlan 31 zapping disable
    # ip multicast vlan 31 proxying disable
    # no ip multicast vlan 31 query-interval
    # no ip multicast vlan 31 query-response-interval
    # no ip multicast vlan 31 last-member-query-interval
    # no ip multicast vlan 31 robustness

    - name: Keep only this configuration
      ale.aos8.aos8_igmp_snooping:
        config:
          vlans:
            - vlan_id: 32
              version: 1
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip multicast admin-state
    # no ip multicast vlan 31 version
    # no ip multicast vlan 32 admin-state
    # ip multicast vlan 32 version 1

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_igmp_snooping:
        config:
          snooping: true
          vlans:
            - vlan_id: 10
              querier: true
              query_max_response_time: 4
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip multicast admin-state enable
    # - ip multicast vlan 10 querying enable
    # - ip multicast vlan 10 query-response-interval 40

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_igmp_snooping:
        running_config: |
          ip multicast admin-state enable
          ip multicast vlan 10 querying enable
        state: parsed

    # Value returned as parsed
    # ------------------------
    # snooping: true
    # vlans:
    #   - vlan_id: 10
    #     querier: true

    - name: Remove the settings of a VLAN
      ale.aos8.aos8_igmp_snooping:
        config:
          vlans:
            - vlan_id: 32
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip multicast vlan 32 version

    - name: Remove every setting
      ale.aos8.aos8_igmp_snooping:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip multicast vlan 31 admin-state
    # no ip multicast admin-state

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
     - dict
     - when the module changed the switch
     - The configuration found on the switch after the module ran.
   * - ``before``
     - dict
     - when ``state`` is ``merged`` or ``replaced`` or ``overridden`` or ``deleted``
     - The configuration found on the switch before the module ran.
   * - ``commands``
     - list
     - when ``state`` is ``merged`` or ``replaced`` or ``overridden`` or ``deleted``
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip multicast admin-state enable", "ip multicast vlan 31 querying enable", "ip multicast vlan 32 admin-state disable"]``
   * - ``gathered``
     - dict
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - dict
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``{"snooping": true, "vlans": [{"querier": true, "vlan_id": 10}]}``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["ip multicast admin-state enable", "ip multicast vlan 10 querying enable", "ip multicast vlan 10 query-response-interval 40"]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
