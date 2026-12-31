.. _ale.aos8.aos8_service_bgp_evpn_node_type_module:

ale.aos8.aos8_service_bgp_evpn_node_type
****************************************

**Resource module to configure the role of a switch in an EVPN fabric**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module sets the role of an Alcatel-Lucent Enterprise OmniSwitch running AOS 8 in an EVPN fabric. AOS uses it for the rules of the external BGP sessions.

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
     - The role of the switch.
   * - – ``node_type``
     - str
     - ``leaf``, ``border-leaf``, ``spine``, ``border-spine``, ``super-spine``
     - The role. The default value is ``leaf``. It is needed, except with ``state=deleted``.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot svcmgr`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` does the same as ``merged``. ``deleted`` puts the role back to ``leaf``. ``config`` is not needed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_evpn_global``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- AOS removes this setting from its configuration when it is ``leaf``, the default value, so ``deleted`` sets ``leaf``.

Examples
--------

.. code-block:: yaml

    - name: Make the switch a spine
      ale.aos8.aos8_service_bgp_evpn_node_type:
        config:
          node_type: spine
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # service bgp-evpn node-type spine

    - name: Read the role of the switch
      ale.aos8.aos8_service_bgp_evpn_node_type:
        state: gathered

    - name: Make the switch a border leaf, replaced state
      ale.aos8.aos8_service_bgp_evpn_node_type:
        config:
          node_type: border-leaf
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # service bgp-evpn node-type border-leaf

    - name: Make the switch a super spine, overridden state
      ale.aos8.aos8_service_bgp_evpn_node_type:
        config:
          node_type: super-spine
        state: overridden

    # Commands sent to the switch
    # ---------------------------
    # service bgp-evpn node-type super-spine

    - name: Show the command without connecting to the switch
      ale.aos8.aos8_service_bgp_evpn_node_type:
        config:
          node_type: border-spine
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - service bgp-evpn node-type border-spine

    - name: Convert a configuration line into structured data
      ale.aos8.aos8_service_bgp_evpn_node_type:
        running_config: "service bgp-evpn node-type border-spine \n"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # node_type: border-spine

    - name: Put the role back to its default value
      ale.aos8.aos8_service_bgp_evpn_node_type:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # service bgp-evpn node-type leaf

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["service bgp-evpn node-type spine"]``
   * - ``gathered``
     - dict
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - dict
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``{"node_type": "border-spine"}``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["service bgp-evpn node-type border-spine"]``

Authors
-------

- ALE AOS8 Collection (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
