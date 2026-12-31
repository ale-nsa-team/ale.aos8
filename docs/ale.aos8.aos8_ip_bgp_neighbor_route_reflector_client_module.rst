.. _ale.aos8.aos8_ip_bgp_neighbor_route_reflector_client_module:

ale.aos8.aos8_ip_bgp_neighbor_route_reflector_client
****************************************************

**Resource module to configure the route reflector client setting of BGP neighbors**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the route reflector client setting of BGP neighbors, in the default VRF, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` makes the whole resource match the task. The neighbors that are not in the task lose this setting. ``deleted`` removes this setting from the given neighbors. Without ``config``, this is done for every neighbor. ``gathered`` reads the configuration of the default VRF from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- This module manages one setting. In new playbooks, prefer ``ale.aos8.aos8_bgp_global``, which manages the whole configuration.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The BGP neighbor must exist. ``ale.aos8.aos8_ip_bgp_neighbor`` creates it. The module checks it first and sends nothing when a neighbor is missing.
- The switch must be a route reflector. ``ale.aos8.aos8_ip_bgp_client_to_client_reflection`` makes it one.

Examples
--------

.. code-block:: yaml

    - name: Set the route reflector client setting of two neighbors
      ale.aos8.aos8_ip_bgp_neighbor_route_reflector_client:
        config:
          - ip_address: 10.10.10.21
          - ip_address: 10.10.10.22
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp neighbor 10.10.10.21 route-reflector-client
    # ip bgp neighbor 10.10.10.22 route-reflector-client

    - name: Give a neighbor already set and another one in the same list
      ale.aos8.aos8_ip_bgp_neighbor_route_reflector_client:
        config:
          - ip_address: 10.10.10.21
          - ip_address: 10.10.10.23
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp neighbor 10.10.10.23 route-reflector-client

    - name: Give a neighbor already set, replaced state
      ale.aos8.aos8_ip_bgp_neighbor_route_reflector_client:
        config:
          - ip_address: 10.10.10.21
        state: replaced

    # No command is sent: the switch already matches the task

    - name: Read the route reflector client setting from the switch
      ale.aos8.aos8_ip_bgp_neighbor_route_reflector_client:
        state: gathered

    - name: Keep it for one neighbor only
      ale.aos8.aos8_ip_bgp_neighbor_route_reflector_client:
        config:
          - ip_address: 10.10.10.23
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip bgp neighbor 10.10.10.21 route-reflector-client

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_ip_bgp_neighbor_route_reflector_client:
        config:
          - ip_address: 192.0.2.1
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip bgp neighbor 192.0.2.1 route-reflector-client

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_bgp_neighbor_route_reflector_client:
        running_config: |
          ip bgp neighbor 192.0.2.1
          ip bgp neighbor 192.0.2.1 route-reflector-client
          vrf RED ip bgp neighbor 192.0.2.9 route-reflector-client
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - ip_address: 192.0.2.1

    - name: Remove it from one neighbor
      ale.aos8.aos8_ip_bgp_neighbor_route_reflector_client:
        config:
          - ip_address: 10.10.10.23
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip bgp neighbor 10.10.10.23 route-reflector-client

    - name: Remove it from every neighbor
      ale.aos8.aos8_ip_bgp_neighbor_route_reflector_client:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip bgp neighbor 10.10.10.21 route-reflector-client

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip bgp neighbor 10.10.10.21 route-reflector-client", "ip bgp neighbor 10.10.10.22 route-reflector-client"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"ip_address": "192.0.2.1"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["ip bgp neighbor 192.0.2.1 route-reflector-client"]``

Authors
-------

- Samuel Yip Kah Yean (@samuelyip74)
- Mathias Guillemot (@mathias-gt)
