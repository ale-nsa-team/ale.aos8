.. _ale.aos8.aos8_ip_bgp_autonomous_system_module:

ale.aos8.aos8_ip_bgp_autonomous_system
**************************************

**Resource module to configure the BGP autonomous system number**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the BGP autonomous system number of the default VRF on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - The BGP autonomous system number. The list takes one entry.
   * - – ``autonomous_system``
     - str
     -
     - Autonomous system number of the switch, as in ``65001``, or in the dotted form, as in ``1.10``. It is needed, except with ``state=deleted``.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot bgp`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` does the same as ``merged``. ``deleted`` sets the default value. ``config`` is not needed. ``gathered`` reads the configuration of the default VRF from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- This module manages one setting. In new playbooks, prefer ``ale.aos8.aos8_bgp_global``, which manages the whole configuration.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- BGP must be loaded. ``ale.aos8.aos8_ip_load_bgp`` loads it.
- AOS refuses the change while BGP is enabled. Disable it first with ``ale.aos8.aos8_ip_bgp_admin_state``. The module does not do it, because it stops every BGP session.
- AOS removes this setting from its configuration when it has its default value, so ``deleted`` sets the default value. It is ``1``.

Examples
--------

.. code-block:: yaml

    - name: Set the BGP autonomous system number
      ale.aos8.aos8_ip_bgp_autonomous_system:
        config:
          - autonomous_system: '65001'
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp autonomous-system 65001

    - name: Change the BGP autonomous system number, replaced state
      ale.aos8.aos8_ip_bgp_autonomous_system:
        config:
          - autonomous_system: '65002'
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # ip bgp autonomous-system 65002

    - name: Change it back, overridden state
      ale.aos8.aos8_ip_bgp_autonomous_system:
        config:
          - autonomous_system: '65001'
        state: overridden

    # Commands sent to the switch
    # ---------------------------
    # ip bgp autonomous-system 65001

    - name: Read the BGP autonomous system number from the switch
      ale.aos8.aos8_ip_bgp_autonomous_system:
        state: gathered

    - name: Put it back to its default value
      ale.aos8.aos8_ip_bgp_autonomous_system:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # ip bgp autonomous-system 1

    - name: Show the command without connecting to the switch
      ale.aos8.aos8_ip_bgp_autonomous_system:
        config:
          - autonomous_system: '65001'
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip bgp autonomous-system 65001

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_bgp_autonomous_system:
        running_config: |
          ip load bgp
          ip bgp autonomous-system 65001
          vrf RED ip bgp autonomous-system 65002
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - autonomous_system: '65001'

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip bgp autonomous-system 65001"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"autonomous_system": "65001"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["ip bgp autonomous-system 65001"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
