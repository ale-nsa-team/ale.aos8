.. _ale.aos8.aos8_ip_load_ospf_module:

ale.aos8.aos8_ip_load_ospf
**************************

**Resource module to load OSPF**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module loads OSPF in a VRF on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8. OSPF must be loaded before it is configured.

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
     - The VRF in which OSPF is loaded.
   * - – ``default``
     - bool
     -
     - Says that the entry is in the default VRF, which is the case when ``config.vrf_name`` is left out.
   * - – ``enabled``
     - bool
     - Default: ``true``
     - Loads OSPF. With ``false``, the module fails when OSPF is already loaded, because AOS cannot unload it.
   * - – ``vrf_name``
     - str
     -
     - Name of the VRF. The default VRF is used when it is left out.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot ospf`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` does the same as ``merged``. ``gathered`` reads the configuration of the VRF given in ``config`` from the switch, or of the default VRF, and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data for the default VRF, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- AOS cannot unload OSPF, so this module has no ``deleted`` state. Only removing a VRF unloads the OSPF of this VRF.

Examples
--------

.. code-block:: yaml

    - name: Load OSPF in the default VRF
      ale.aos8.aos8_ip_load_ospf:
        config:
          enabled: true
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip load ospf

    - name: Load OSPF in a VRF
      ale.aos8.aos8_ip_load_ospf:
        config:
          vrf_name: RED
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip load ospf

    - name: Load OSPF in a VRF, replaced state
      ale.aos8.aos8_ip_load_ospf:
        config:
          vrf_name: BLUE
          enabled: true
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # vrf BLUE ip load ospf

    - name: Load OSPF in a VRF, overridden state
      ale.aos8.aos8_ip_load_ospf:
        config:
          vrf_name: RED
        state: overridden

    # No command is sent: the switch already matches the task

    - name: Read whether OSPF is loaded in the default VRF
      ale.aos8.aos8_ip_load_ospf:
        state: gathered

    - name: Read whether OSPF is loaded in a VRF
      ale.aos8.aos8_ip_load_ospf:
        config:
          vrf_name: RED
        state: gathered

    - name: Show the command for the default VRF without connecting to the switch
      ale.aos8.aos8_ip_load_ospf:
        config:
          default: true
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip load ospf

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_load_ospf:
        running_config: |
          ip load ospf
          vrf RED ip load ospf
        state: parsed

    # Value returned as parsed
    # ------------------------
    # enabled: true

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
     - when ``state`` is ``merged`` or ``replaced`` or ``overridden``
     - The configuration found on the switch before the module ran.
   * - ``commands``
     - list
     - when ``state`` is ``merged`` or ``replaced`` or ``overridden``
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["vrf RED ip load ospf"]``
   * - ``gathered``
     - dict
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - dict
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``{"enabled": true}``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["ip load ospf"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
