.. _ale.aos8.aos8_ip_bgp_client_to_client_reflection_module:

ale.aos8.aos8_ip_bgp_client_to_client_reflection
************************************************

**Resource module to configure the BGP route reflection**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the BGP route reflection of the default VRF on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - The BGP route reflection.
   * - – ``enabled``
     - bool
     - Default: ``true``
     - Makes the switch a route reflector.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot bgp`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` does the same as ``merged``. ``deleted`` removes the setting. ``config`` is not needed. ``gathered`` reads the configuration of the default VRF from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- This module manages one setting. In new playbooks, prefer ``ale.aos8.aos8_bgp_global``, which manages the whole configuration.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- BGP must be loaded. ``ale.aos8.aos8_ip_load_bgp`` loads it.
- AOS refuses the change while BGP is enabled. Disable it first with ``ale.aos8.aos8_ip_bgp_admin_state``. The module does not do it, because it stops every BGP session.
- The clients are set with ``ale.aos8.aos8_ip_bgp_neighbor_route_reflector_client``.
- Turning route reflection off removes the cluster ID.

Examples
--------

.. code-block:: yaml

    - name: Set the BGP route reflection
      ale.aos8.aos8_ip_bgp_client_to_client_reflection:
        config:
          enabled: true
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp client-to-client reflection

    - name: Turn it off with the option, replaced state
      ale.aos8.aos8_ip_bgp_client_to_client_reflection:
        config:
          enabled: false
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # no ip bgp client-to-client reflection

    - name: Turn it on again, overridden state
      ale.aos8.aos8_ip_bgp_client_to_client_reflection:
        config:
          enabled: true
        state: overridden

    # Commands sent to the switch
    # ---------------------------
    # ip bgp client-to-client reflection

    - name: Read the BGP route reflection from the switch
      ale.aos8.aos8_ip_bgp_client_to_client_reflection:
        state: gathered

    - name: Remove it
      ale.aos8.aos8_ip_bgp_client_to_client_reflection:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip bgp client-to-client reflection

    - name: Show the command without connecting to the switch
      ale.aos8.aos8_ip_bgp_client_to_client_reflection:
        config:
          enabled: true
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip bgp client-to-client reflection

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_bgp_client_to_client_reflection:
        running_config: |
          ip load bgp
          ip bgp client-to-client reflection
          vrf RED ip bgp client-to-client reflection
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
     - when ``state`` is ``merged`` or ``replaced`` or ``overridden`` or ``deleted``
     - The configuration found on the switch before the module ran.
   * - ``commands``
     - list
     - when ``state`` is ``merged`` or ``replaced`` or ``overridden`` or ``deleted``
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip bgp client-to-client reflection"]``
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
     - The commands for the given configuration. Sample: ``["ip bgp client-to-client reflection"]``

Authors
-------

- Samuel Yip Kah Yean (@samuelyip74)
- Mathias Guillemot (@mathias-gt)
