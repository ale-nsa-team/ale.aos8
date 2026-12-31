.. _ale.aos8.aos8_ip_bgp_bfd_state_module:

ale.aos8.aos8_ip_bgp_bfd_state
******************************

**Resource module to configure the BFD state of BGP**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the BFD state of BGP of the default VRF on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - The BFD state of BGP.
   * - – ``bfd_state``
     - str
     - ``enable``, ``disable``
     - Enables or disables BFD for BGP. It is needed, except with ``state=deleted``.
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
- BFD must also be enabled on the switch, with ``ale.aos8.aos8_ip_bfd_admin_state``, and on the neighbors, with ``ale.aos8.aos8_ip_bgp_neighbor_bfd_state``.
- AOS removes this setting from its configuration when it has its default value, so ``deleted`` sets the default value. It is ``disable``.

Examples
--------

.. code-block:: yaml

    - name: Set the BFD state of BGP
      ale.aos8.aos8_ip_bgp_bfd_state:
        config:
          bfd_state: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp bfd-state enable

    - name: Change the BFD state of BGP, replaced state
      ale.aos8.aos8_ip_bgp_bfd_state:
        config:
          bfd_state: disable
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # ip bgp bfd-state disable

    - name: Change it back, overridden state
      ale.aos8.aos8_ip_bgp_bfd_state:
        config:
          bfd_state: enable
        state: overridden

    # Commands sent to the switch
    # ---------------------------
    # ip bgp bfd-state enable

    - name: Read the BFD state of BGP from the switch
      ale.aos8.aos8_ip_bgp_bfd_state:
        state: gathered

    - name: Put it back to its default value
      ale.aos8.aos8_ip_bgp_bfd_state:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # ip bgp bfd-state disable

    - name: Show the command without connecting to the switch
      ale.aos8.aos8_ip_bgp_bfd_state:
        config:
          bfd_state: enable
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip bgp bfd-state enable

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_bgp_bfd_state:
        running_config: |
          ip load bgp
          ip bgp bfd-state enable
          vrf RED ip bgp bfd-state disable
        state: parsed

    # Value returned as parsed
    # ------------------------
    # bfd_state: enable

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip bgp bfd-state enable"]``
   * - ``gathered``
     - dict
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - dict
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``{"bfd_state": "enable"}``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["ip bgp bfd-state enable"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
