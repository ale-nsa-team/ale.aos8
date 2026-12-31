.. _ale.aos8.aos8_ip_bgp_neighbor_bfd_state_module:

ale.aos8.aos8_ip_bgp_neighbor_bfd_state
***************************************

**Resource module to configure the BFD state of BGP neighbors**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the BFD state of BGP neighbors, in the default VRF, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
   * - – ``bfd_state``
     - str
     - ``enable``, ``disable``
     - Enables or disables BFD for the neighbor. It is needed, except with ``state=deleted``.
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
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` makes the whole resource match the task. The neighbors that are not in the task go back to ``disable``. ``deleted`` sets the default value for the given neighbors. Without ``config``, this is done for every neighbor. ``gathered`` reads the configuration of the default VRF from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- This module manages one setting. In new playbooks, prefer ``ale.aos8.aos8_bgp_global``, which manages the whole configuration.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The BGP neighbor must exist. ``ale.aos8.aos8_ip_bgp_neighbor`` creates it. The module checks it first and sends nothing when a neighbor is missing.
- BFD must also be enabled for BGP, with ``ale.aos8.aos8_ip_bgp_bfd_state``, and on the switch, with ``ale.aos8.aos8_ip_bfd_admin_state``.
- AOS removes this setting from its configuration when it has its default value, so ``deleted`` sets the default value. It is ``disable``.

Examples
--------

.. code-block:: yaml

    - name: Set the BFD state of two neighbors
      ale.aos8.aos8_ip_bgp_neighbor_bfd_state:
        config:
          - ip_address: 10.10.10.21
            bfd_state: enable
          - ip_address: 10.10.10.22
            bfd_state: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp neighbor 10.10.10.21 bfd-state enable
    # ip bgp neighbor 10.10.10.22 bfd-state enable

    - name: Give a neighbor already set and another one in the same list
      ale.aos8.aos8_ip_bgp_neighbor_bfd_state:
        config:
          - ip_address: 10.10.10.21
            bfd_state: enable
          - ip_address: 10.10.10.23
            bfd_state: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp neighbor 10.10.10.23 bfd-state enable

    - name: Disable it for one neighbor, replaced state
      ale.aos8.aos8_ip_bgp_neighbor_bfd_state:
        config:
          - ip_address: 10.10.10.22
            bfd_state: disable
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # ip bgp neighbor 10.10.10.22 bfd-state disable

    - name: Read the BFD state from the switch
      ale.aos8.aos8_ip_bgp_neighbor_bfd_state:
        state: gathered

    - name: Keep it for one neighbor only
      ale.aos8.aos8_ip_bgp_neighbor_bfd_state:
        config:
          - ip_address: 10.10.10.23
            bfd_state: enable
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # ip bgp neighbor 10.10.10.21 bfd-state disable

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_ip_bgp_neighbor_bfd_state:
        config:
          - ip_address: 192.0.2.1
            bfd_state: enable
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip bgp neighbor 192.0.2.1 bfd-state enable

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_bgp_neighbor_bfd_state:
        running_config: |
          ip bgp neighbor 192.0.2.1
          ip bgp neighbor 192.0.2.1 bfd-state enable
          vrf RED ip bgp neighbor 192.0.2.9 bfd-state enable
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - ip_address: 192.0.2.1
    #   bfd_state: enable

    - name: Put one neighbor back to the default value
      ale.aos8.aos8_ip_bgp_neighbor_bfd_state:
        config:
          - ip_address: 10.10.10.23
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # ip bgp neighbor 10.10.10.23 bfd-state disable

    - name: Put every neighbor back to the default value
      ale.aos8.aos8_ip_bgp_neighbor_bfd_state:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # ip bgp neighbor 10.10.10.21 bfd-state disable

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip bgp neighbor 10.10.10.21 bfd-state enable", "ip bgp neighbor 10.10.10.22 bfd-state enable"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"bfd_state": "enable", "ip_address": "192.0.2.1"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["ip bgp neighbor 192.0.2.1 bfd-state enable"]``

Authors
-------

- Ansible AOS8 Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
