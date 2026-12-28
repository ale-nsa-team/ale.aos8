.. _ale.aos8.aos8_ip_pim_interface_module:

ale.aos8.aos8_ip_pim_interface
******************************

**Resource module to configure PIM interfaces**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages PIM interfaces on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of PIM interfaces.
   * - – ``default``
     - bool
     -
     - Says that the entry is in the default VRF, which is the case when ``config[].vrf_name`` is left out.
   * - – ``df_election_robustness``
     - int
     -
     - Number of lost messages that makes the election of the designated forwarder fail, from 1 to 65535. The default value is 3.
   * - – ``dr_priority``
     - int
     -
     - Priority to become the designated router, from 1 to 192. The highest one wins. The default value is 1.
   * - – ``graft_retry_interval``
     - int
     -
     - Shortest time between two Graft messages, in seconds, from 0 to 65535. It is used in dense mode. The default value is 3.
   * - – ``hello_holdtime``
     - int
     -
     - Hold time given in the Hello messages, in seconds, from 0 to 65535. The default value is 105.
   * - – ``hello_interval``
     - int
     -
     - Time between two Hello messages, in seconds, from 0 to 18000. The default value is 30.
   * - – ``if_name``
     - str / **required**
     -
     - Name of the IP interface. It is case sensitive and can contain spaces.
   * - – ``joinprune_delay``
     - int
     -
     - Delay of the Join/Prune messages, in milliseconds, from 0 to 32767. The default value is 0.
   * - – ``joinprune_holdtime``
     - int
     -
     - Hold time given in the Join/Prune messages, in seconds, from 0 to 65535. The default value is 210.
   * - – ``joinprune_interval``
     - int
     -
     - Time between two Join/Prune messages, in seconds, from 0 to 18000. The default value is 60.
   * - – ``joinprune_mtu``
     - int
     -
     - Largest size of the Join/Prune packets, in bytes, from 0 to 9198. The default value is 0.
   * - – ``override_interval``
     - int
     -
     - Override interval given in the Hello messages, in milliseconds. The default value is 2500.
   * - – ``prune_delay``
     - int
     -
     - Propagation delay expected on the network, in milliseconds, from 0 to 32767. The default value is 500.
   * - – ``prune_limit_interval``
     - int
     -
     - Shortest time between two Prune messages, in seconds, from 0 to 65535. It is used in dense mode. The default value is 60.
   * - – ``stub``
     - bool
     -
     - Makes the interface a stub: it sends no PIM packet and ignores the ones it receives. The default value is ``false``.
   * - – ``triggered_hello``
     - int
     -
     - Longest time before a triggered Hello message, in seconds, from 0 to 60. The default value is 5.
   * - – ``vrf_name``
     - str
     -
     - Name of the VRF. The default VRF is used when it is left out.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot ipmr`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given entry match the task exactly. Attributes that are left out go back to their default value. ``overridden`` makes the whole resource match the task. PIM interfaces found on the switch that are not in the task are removed, in every VRF. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- PIM must be loaded in the VRF, with the command ``ip load pim``.
- The IP interface must be associated with a VLAN.
- ``config[].joinprune_mtu`` and ``config[].joinprune_delay`` are only supported on the OmniSwitch 6860 and 6900. They were not tested on a switch.

Examples
--------

.. code-block:: yaml

    - name: Create PIM interfaces, one of them a stub in a VRF
      ale.aos8.aos8_ip_pim_interface:
        config:
          - if_name: val 31
          - if_name: red33
            vrf_name: RED
            stub: true
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip pim interface "val 31"
    # vrf RED ip pim interface "red33" stub

    - name: Give an existing interface and a new one in the same list
      ale.aos8.aos8_ip_pim_interface:
        config:
          - if_name: val 31
            default: true
            stub: false
          - if_name: val32
            dr_priority: 5
            hello_interval: 40
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip pim interface "val32" hello-interval 40 dr-priority 5

    - name: Read the PIM interfaces from the switch
      ale.aos8.aos8_ip_pim_interface:
        state: gathered

    - name: Make an interface match the task exactly (the rest goes back to the default values)
      ale.aos8.aos8_ip_pim_interface:
        config:
          - if_name: val32
            dr_priority: 7
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # ip pim interface "val32" hello-interval 30 dr-priority 7

    - name: Remove the stub setting
      ale.aos8.aos8_ip_pim_interface:
        config:
          - if_name: red33
            vrf_name: RED
            stub: false
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip pim interface "red33" no stub

    - name: Keep only one PIM interface (every other one is removed)
      ale.aos8.aos8_ip_pim_interface:
        config:
          - if_name: val32
            dr_priority: 7
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip pim interface "val 31"
    # vrf RED no ip pim interface "red33"

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_ip_pim_interface:
        config:
          - if_name: users
            joinprune_mtu: 1400
            joinprune_delay: 100
            stub: true
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip pim interface "users" joinprune-mtu 1400 joinprune-delay 100 stub

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_pim_interface:
        running_config: "ip load pim\nip pim interface \"users\" hello-interval 60 dr-priority 5 stub\n\
          vrf RED ip pim interface \"red33\" \n"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - if_name: users
    #   hello_interval: 60
    #   dr_priority: 5
    #   stub: true
    # - if_name: red33
    #   vrf_name: RED

    - name: Remove a PIM interface
      ale.aos8.aos8_ip_pim_interface:
        config:
          - if_name: val32
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip pim interface "val32"

    - name: Remove every PIM interface
      ale.aos8.aos8_ip_pim_interface:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip pim interface "val 31"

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip pim interface \"val 31\"", "vrf RED ip pim interface \"red33\" stub"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"dr_priority": 5, "hello_interval": 60, "if_name": "users", "stub": true}, {"if_name": "red33", "vrf_name": "RED"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["ip pim interface \"users\" joinprune-mtu 1400 joinprune-delay 100 stub"]``

Authors
-------

- Ho Le (!UNKNOWN)
- Mathias Guillemot (@mathias-gt)
