.. _ale.aos8.aos8_ip_bgp_cluster_id_module:

ale.aos8.aos8_ip_bgp_cluster_id
*******************************

**Resource module to configure the BGP cluster ID**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the BGP cluster ID of the default VRF on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - The BGP cluster ID. The list takes one entry.
   * - – ``ip_address``
     - str
     -
     - Cluster ID of the route reflector, written as an IPv4 address. It is needed, except with ``state=deleted``.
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
- Route reflection must be enabled. ``ale.aos8.aos8_ip_bgp_client_to_client_reflection`` enables it, and disabling it removes the cluster ID.
- AOS removes this setting from its configuration when it has its default value, so ``deleted`` sets the default value. It is ``0.0.0.0``.

Examples
--------

.. code-block:: yaml

    - name: Set the BGP cluster ID
      ale.aos8.aos8_ip_bgp_cluster_id:
        config:
          - ip_address: 1.1.1.1
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp cluster-id 1.1.1.1

    - name: Change the BGP cluster ID, replaced state
      ale.aos8.aos8_ip_bgp_cluster_id:
        config:
          - ip_address: 2.2.2.2
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # ip bgp cluster-id 2.2.2.2

    - name: Change it back, overridden state
      ale.aos8.aos8_ip_bgp_cluster_id:
        config:
          - ip_address: 1.1.1.1
        state: overridden

    # Commands sent to the switch
    # ---------------------------
    # ip bgp cluster-id 1.1.1.1

    - name: Read the BGP cluster ID from the switch
      ale.aos8.aos8_ip_bgp_cluster_id:
        state: gathered

    - name: Put it back to its default value
      ale.aos8.aos8_ip_bgp_cluster_id:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # ip bgp cluster-id 0.0.0.0

    - name: Show the command without connecting to the switch
      ale.aos8.aos8_ip_bgp_cluster_id:
        config:
          - ip_address: 1.1.1.1
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip bgp cluster-id 1.1.1.1

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_bgp_cluster_id:
        running_config: |
          ip load bgp
          ip bgp cluster-id 1.1.1.1
          vrf RED ip bgp cluster-id 2.2.2.2
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - ip_address: 1.1.1.1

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip bgp cluster-id 1.1.1.1"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"ip_address": "1.1.1.1"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["ip bgp cluster-id 1.1.1.1"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
