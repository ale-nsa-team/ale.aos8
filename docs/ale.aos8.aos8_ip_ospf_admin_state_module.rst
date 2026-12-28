.. _ale.aos8.aos8_ip_ospf_admin_state_module:

ale.aos8.aos8_ip_ospf_admin_state
*********************************

**Resource module to enable or disable OSPF in a VRF**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module enables or disables OSPF in a VRF on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - The state of OSPF. It applies to one VRF.
   * - – ``admin_state``
     - str
     - ``enable`` (default), ``disable``
     - Enables or disables OSPF.
   * - – ``default``
     - bool
     -
     - Says that the entry is in the default VRF, which is the case when ``config.vrf_name`` is left out.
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

    - name: Enable OSPF in the default VRF
      ale.aos8.aos8_ip_ospf_admin_state:
        config:
          admin_state: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip ospf admin-state enable

    - name: Enable OSPF in a VRF
      ale.aos8.aos8_ip_ospf_admin_state:
        config:
          admin_state: enable
          vrf_name: RED
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip ospf admin-state enable

    - name: Read the state in the default VRF
      ale.aos8.aos8_ip_ospf_admin_state:
        state: gathered

    - name: Read the state in a VRF
      ale.aos8.aos8_ip_ospf_admin_state:
        config:
          vrf_name: RED
        state: gathered

    - name: Disable OSPF in a VRF, replaced state
      ale.aos8.aos8_ip_ospf_admin_state:
        config:
          admin_state: disable
          vrf_name: RED
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip ospf admin-state disable

    - name: Disable OSPF in the default VRF, overridden state
      ale.aos8.aos8_ip_ospf_admin_state:
        config:
          admin_state: disable
          default: true
        state: overridden

    # Commands sent to the switch
    # ---------------------------
    # ip ospf admin-state disable

    - name: Put the state back to its default value
      ale.aos8.aos8_ip_ospf_admin_state:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # ip ospf admin-state disable

    - name: Put the state back to its default value in a VRF
      ale.aos8.aos8_ip_ospf_admin_state:
        config:
          vrf_name: RED
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip ospf admin-state disable

    - name: Show the command without connecting to the switch
      ale.aos8.aos8_ip_ospf_admin_state:
        config:
          admin_state: enable
          vrf_name: BLUE
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf BLUE ip ospf admin-state enable

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_ospf_admin_state:
        running_config: |
          ip ospf admin-state enable
          vrf RED ip ospf admin-state enable
        state: parsed

    # Value returned as parsed
    # ------------------------
    # admin_state: enable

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip ospf admin-state enable"]``
   * - ``gathered``
     - dict
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - dict
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``{"admin_state": "enable"}``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf BLUE ip ospf admin-state enable"]``

Authors
-------

- Samuel Yip Kah Yean (@samuelyip74)
- Mathias Guillemot (@mathias-gt)
