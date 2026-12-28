.. _ale.aos8.aos8_ip_ospf_bfd_state_module:

ale.aos8.aos8_ip_ospf_bfd_state
*******************************

**Resource module to enable or disable BFD for OSPF in a VRF**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module enables or disables BFD for OSPF in a VRF on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - The state of BFD in OSPF. It applies to one VRF.
   * - – ``default``
     - bool
     -
     - Says that the entry is in the default VRF, which is the case when ``config.vrf_name`` is left out.
   * - – ``state``
     - str
     - ``enable``, ``disable``
     - Enables or disables BFD for OSPF.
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
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` does the same as ``merged``. ``deleted`` puts the setting back to its default value, in the VRF given in ``config`` or in the default VRF. ``gathered`` reads the configuration of the VRF given in ``config`` from the switch, or of the default VRF, and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data for the default VRF, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_ospfv2``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- OSPF must be loaded in the VRF. ``ale.aos8.aos8_ip_load_ospf`` loads it.
- AOS removes this setting from its configuration when it has its default value, so ``deleted`` sets the default value. It is ``disable``.

Examples
--------

.. code-block:: yaml

    - name: Enable BFD for OSPF in the default VRF
      ale.aos8.aos8_ip_ospf_bfd_state:
        config:
          state: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip ospf bfd-state enable

    - name: Enable BFD for OSPF in a VRF
      ale.aos8.aos8_ip_ospf_bfd_state:
        config:
          state: enable
          vrf_name: RED
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip ospf bfd-state enable

    - name: Read the state in the default VRF
      ale.aos8.aos8_ip_ospf_bfd_state:
        state: gathered

    - name: Read the state in a VRF
      ale.aos8.aos8_ip_ospf_bfd_state:
        config:
          vrf_name: RED
        state: gathered

    - name: Disable BFD for OSPF in a VRF, replaced state
      ale.aos8.aos8_ip_ospf_bfd_state:
        config:
          state: disable
          vrf_name: RED
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip ospf bfd-state disable

    - name: Disable BFD for OSPF in the default VRF, overridden state
      ale.aos8.aos8_ip_ospf_bfd_state:
        config:
          state: disable
          default: true
        state: overridden

    # Commands sent to the switch
    # ---------------------------
    # ip ospf bfd-state disable

    - name: Put the state back to its default value
      ale.aos8.aos8_ip_ospf_bfd_state:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # ip ospf bfd-state disable

    - name: Put the state back to its default value in a VRF
      ale.aos8.aos8_ip_ospf_bfd_state:
        config:
          vrf_name: RED
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip ospf bfd-state disable

    - name: Show the command without connecting to the switch
      ale.aos8.aos8_ip_ospf_bfd_state:
        config:
          state: enable
          vrf_name: BLUE
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf BLUE ip ospf bfd-state enable

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_ospf_bfd_state:
        running_config: |
          ip ospf bfd-state enable
          vrf RED ip ospf bfd-state enable
        state: parsed

    # Value returned as parsed
    # ------------------------
    # state: enable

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip ospf bfd-state enable"]``
   * - ``gathered``
     - dict
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - dict
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``{"state": "enable"}``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf BLUE ip ospf bfd-state enable"]``

Authors
-------

- Ansible Network Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
