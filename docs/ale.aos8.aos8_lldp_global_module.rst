.. _ale.aos8.aos8_lldp_global_module:

ale.aos8.aos8_lldp_global
*************************

**Resource module to configure LLDP on the switch**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages LLDP for the whole switch, with the agent for the nearest bridge, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - The LLDP configuration.
   * - – ``enabled``
     - bool
     -
     - Sends and receives LLDP frames. The default value is ``true``. A switch that only sends or only receives them has ``true``.
   * - – ``hold_multiplier``
     - int
     -
     - Number of ``config.timer`` after which the neighbor forgets the switch, from 2 to 10. The default value is ``4``.
   * - – ``reinit``
     - int
     -
     - Time before a port starts again after a change of its state, in seconds, from 1 to 10. The default value is ``2``.
   * - – ``timer``
     - int
     -
     - Time between two frames, in seconds, from 5 to 32768. The default value is ``30``.
   * - – ``tlv_select``
     - dict
     -
     - The optional information in the frames.
   * - – – ``management_address``
     - bool
     -
     - Sends the management address. The default value is ``false``.
   * - – – ``port_description``
     - bool
     -
     - Sends the description of the port. The default value is ``false``.
   * - – – ``port_vlan``
     - bool
     -
     - Sends the default VLAN of the port. AOS changes it together with ``config.tlv_select.vlan_name``. The default value is ``false``.
   * - – – ``system_capabilities``
     - bool
     -
     - Sends the capabilities of the switch. The default value is ``true``.
   * - – – ``system_description``
     - bool
     -
     - Sends the description of the switch. The default value is ``false``.
   * - – – ``system_name``
     - bool
     -
     - Sends the name of the switch. The default value is ``false``.
   * - – – ``vlan_name``
     - bool
     -
     - Sends the names of the VLANs. AOS changes it together with ``config.tlv_select.port_vlan``. The default value is ``false``.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot lldp`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes the LLDP configuration match the task exactly. The options that are left out go back to their default value. ``overridden`` does the same as ``replaced``. ``deleted`` puts every option back to its default value. ``config`` is not needed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The settings of a port, and the ones of the other LLDP agents, are not read.
- A setting of the switch replaces the same setting of the ports. When the ports do not all have the same value, AOS no longer has a value for the switch, and the module sets it again when it is in the task.
- Nothing is sent when the switch already has the value.

Examples
--------

.. code-block:: yaml

    - name: Announce the name, the description and the address of the switch
      ale.aos8.aos8_lldp_global:
        config:
          tlv_select:
            system_name: true
            system_description: true
            port_description: true
            management_address: true
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # lldp nearest-bridge chassis tlv management management-address enable
    # lldp nearest-bridge chassis tlv management port-description enable
    # lldp nearest-bridge chassis tlv management system-description enable
    # lldp nearest-bridge chassis tlv management system-name enable

    - name: Change the timers
      ale.aos8.aos8_lldp_global:
        config:
          enabled: true
          timer: 40
          hold_multiplier: 6
          reinit: 4
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # lldp transmit interval 40
    # lldp transmit hold-multiplier 6
    # lldp reinit delay 4

    - name: Announce the VLANs, and no longer the capabilities
      ale.aos8.aos8_lldp_global:
        config:
          tlv_select:
            port_vlan: true
            vlan_name: true
            system_capabilities: false
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # lldp nearest-bridge chassis tlv management system-capabilities disable
    # lldp nearest-bridge chassis tlv dot1 port-vlan enable

    - name: Read the LLDP configuration from the switch
      ale.aos8.aos8_lldp_global:
        state: gathered

    - name: Make the LLDP configuration match the task exactly
      ale.aos8.aos8_lldp_global:
        config:
          enabled: false
          timer: 60
          tlv_select:
            system_name: true
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # lldp nearest-bridge chassis lldpdu disable
    # lldp transmit interval 60
    # lldp transmit hold-multiplier 4
    # lldp reinit delay 2
    # lldp nearest-bridge chassis tlv management management-address disable
    # lldp nearest-bridge chassis tlv management port-description disable
    # lldp nearest-bridge chassis tlv management system-capabilities enable
    # lldp nearest-bridge chassis tlv management system-description disable
    # lldp nearest-bridge chassis tlv dot1 port-vlan disable

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_lldp_global:
        config:
          hold_multiplier: 3
          tlv_select:
            system_name: true
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - lldp transmit hold-multiplier 3
    # - lldp nearest-bridge chassis tlv management system-name enable

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_lldp_global:
        running_config: |
          lldp transmit interval 40
          lldp nearest-bridge chassis tlv management port-description enable system-name enable
        state: parsed

    # Value returned as parsed
    # ------------------------
    # timer: 40
    # tlv_select:
    #   port_description: true
    #   system_name: true

    - name: Put LLDP back to its default values
      ale.aos8.aos8_lldp_global:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # lldp transmit interval 30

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["lldp nearest-bridge chassis tlv management management-address enable", "lldp nearest-bridge chassis tlv management port-description enable", "lldp nearest-bridge chassis tlv management system-description enable", "lldp nearest-bridge chassis tlv management system-name enable"]``
   * - ``gathered``
     - dict
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - dict
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``{"timer": 40, "tlv_select": {"port_description": true, "system_name": true}}``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["lldp transmit hold-multiplier 3", "lldp nearest-bridge chassis tlv management system-name enable"]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
