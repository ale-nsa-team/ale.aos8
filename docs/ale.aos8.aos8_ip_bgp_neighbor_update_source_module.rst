.. _ale.aos8.aos8_ip_bgp_neighbor_update_source_module:

ale.aos8.aos8_ip_bgp_neighbor_update_source
*******************************************

**Resource module to configure the update source of BGP neighbors**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the update source of BGP neighbors, in the default VRF, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of BGP neighbors.
   * - – ``interface_name``
     - str
     -
     - Name of the IP interface whose address is the source of the session. AOS chooses the interface when it is left out. Give the name and not the address: AOS replaces an address by the name of its interface, and the module would then find a difference at each run.
   * - – ``ip_address``
     - str / **required**
     -
     - IPv4 address of the neighbor.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot bgp`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given neighbor match the task. ``overridden`` makes the whole resource match the task. The neighbors that are not in the task lose this setting. ``deleted`` removes this setting from the given neighbors. Without ``config``, this is done for every neighbor. ``gathered`` reads the configuration of the default VRF from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- This module manages one setting. In new playbooks, prefer ``ale.aos8.aos8_bgp_global``, which manages the whole configuration.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The BGP neighbor must exist. ``ale.aos8.aos8_ip_bgp_neighbor`` creates it. The module checks it first and sends nothing when a neighbor is missing.
- The session with the neighbor is restarted.

Examples
--------

.. code-block:: yaml

    - name: Set the update source of two neighbors
      ale.aos8.aos8_ip_bgp_neighbor_update_source:
        config:
          - ip_address: 10.10.10.21
            interface_name: Loopback0
          - ip_address: 10.10.10.22
            interface_name: Loopback0
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp neighbor 10.10.10.21 update-source "Loopback0"
    # ip bgp neighbor 10.10.10.22 update-source "Loopback0"

    - name: Give a neighbor already set and another one in the same list
      ale.aos8.aos8_ip_bgp_neighbor_update_source:
        config:
          - ip_address: 10.10.10.21
            interface_name: Loopback0
          - ip_address: 10.10.10.23
            interface_name: int_10
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp neighbor 10.10.10.23 update-source "int_10"

    - name: Change the update source, replaced state
      ale.aos8.aos8_ip_bgp_neighbor_update_source:
        config:
          - ip_address: 10.10.10.21
            interface_name: int_10
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # ip bgp neighbor 10.10.10.21 update-source "int_10"

    - name: Let AOS choose the interface again
      ale.aos8.aos8_ip_bgp_neighbor_update_source:
        config:
          - ip_address: 10.10.10.21
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # ip bgp neighbor 10.10.10.21 update-source

    - name: Read the update source from the switch
      ale.aos8.aos8_ip_bgp_neighbor_update_source:
        state: gathered

    - name: Keep it for one neighbor only
      ale.aos8.aos8_ip_bgp_neighbor_update_source:
        config:
          - ip_address: 10.10.10.23
            interface_name: int_10
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # ip bgp neighbor 10.10.10.21 update-source

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_ip_bgp_neighbor_update_source:
        config:
          - ip_address: 192.0.2.1
            interface_name: Loopback0
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip bgp neighbor 192.0.2.1 update-source "Loopback0"

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_bgp_neighbor_update_source:
        running_config: |
          ip bgp neighbor 192.0.2.1
          ip bgp neighbor 192.0.2.1 update-source "Loopback0"
          vrf RED ip bgp neighbor 192.0.2.9 update-source "Loopback0"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - ip_address: 192.0.2.1
    #   interface_name: Loopback0

    - name: Remove it from one neighbor
      ale.aos8.aos8_ip_bgp_neighbor_update_source:
        config:
          - ip_address: 10.10.10.23
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # ip bgp neighbor 10.10.10.23 update-source

    - name: Remove it from every neighbor
      ale.aos8.aos8_ip_bgp_neighbor_update_source:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # ip bgp neighbor 10.10.10.21 update-source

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip bgp neighbor 10.10.10.21 update-source \"Loopback0\"", "ip bgp neighbor 10.10.10.22 update-source \"Loopback0\""]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"interface_name": "Loopback0", "ip_address": "192.0.2.1"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["ip bgp neighbor 192.0.2.1 update-source \"Loopback0\""]``

Authors
-------

- Ansible AOS8 Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
