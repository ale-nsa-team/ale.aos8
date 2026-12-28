.. _ale.aos8.aos8_bgp_address_family_module:

ale.aos8.aos8_bgp_address_family
********************************

**Resource module to configure the address families of BGP**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module enables the address families of BGP, and activates them for the neighbors, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8. It manages the EVPN address family.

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
     - The address families of BGP.
   * - – ``address_family``
     - list / elements=dict
     -
     - The address families, for each VRF.
   * - – – ``afi``
     - str / **required**
     - ``l2vpn``
     - Address family.
   * - – – ``neighbors``
     - list / elements=dict
     -
     - The neighbors that use the address family.
   * - – – – ``activate``
     - bool
     -
     - Activates the address family for the neighbor. A neighbor that is given without this option is activated.
   * - – – – ``neighbor_address``
     - str / **required**
     -
     - IPv4 address of the neighbor.
   * - – – ``safi``
     - str
     - ``evpn`` (default)
     - Subsequent address family.
   * - – – ``vrf``
     - str
     -
     - Name of the VRF. The default VRF is used when it is left out.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot bgp`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given address family match the task exactly. It is no longer active for the neighbors that are not in the task. ``overridden`` does the same, and removes the address families that are not in the task, in every VRF. ``deleted`` removes the given address families, and deactivates them for every neighbor. Without ``config``, this is done for every address family. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The neighbors must exist. ``ale.aos8.aos8_bgp_global`` creates them.
- AOS enables or disables an address family only while BGP is disabled. The module does not do it, because it stops every BGP session. For a new configuration, create the neighbors first, then the address family, and give ``ale.aos8.aos8_bgp_global#module:config.admin_state=enable`` in a last task.

Examples
--------

.. code-block:: yaml

    - name: Enable the EVPN address family and activate it for two neighbors
      ale.aos8.aos8_bgp_address_family:
        config:
          address_family:
            - afi: l2vpn
              safi: evpn
              neighbors:
                - neighbor_address: 10.10.10.21
                  activate: true
                - neighbor_address: 10.10.10.22
                  activate: true
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp address-family evpn
    # ip bgp neighbor 10.10.10.21 activate-evpn
    # ip bgp neighbor 10.10.10.22 activate-evpn

    - name: Give a neighbor that has it and a new one in the same list
      ale.aos8.aos8_bgp_address_family:
        config:
          address_family:
            - afi: l2vpn
              safi: evpn
              neighbors:
                - neighbor_address: 10.10.10.21
                - neighbor_address: 10.10.10.23
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp neighbor 10.10.10.23 activate-evpn

    - name: Deactivate it for a neighbor
      ale.aos8.aos8_bgp_address_family:
        config:
          address_family:
            - afi: l2vpn
              safi: evpn
              neighbors:
                - neighbor_address: 10.10.10.23
                  activate: false
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # no ip bgp neighbor 10.10.10.23 activate-evpn

    - name: Read the address families from the switch
      ale.aos8.aos8_bgp_address_family:
        state: gathered

    - name: Keep it for one neighbor only
      ale.aos8.aos8_bgp_address_family:
        config:
          address_family:
            - afi: l2vpn
              safi: evpn
              neighbors:
                - neighbor_address: 10.10.10.22
                  activate: true
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # no ip bgp neighbor 10.10.10.21 activate-evpn

    - name: Keep it for another neighbor only, overridden state
      ale.aos8.aos8_bgp_address_family:
        config:
          address_family:
            - afi: l2vpn
              safi: evpn
              neighbors:
                - neighbor_address: 10.10.10.21
                  activate: true
        state: overridden

    # Commands sent to the switch
    # ---------------------------
    # no ip bgp neighbor 10.10.10.22 activate-evpn
    # ip bgp neighbor 10.10.10.21 activate-evpn

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_bgp_address_family:
        config:
          address_family:
            - afi: l2vpn
              safi: evpn
              neighbors:
                - neighbor_address: 1.1.1.1
                  activate: true
              vrf: RED
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf RED ip bgp address-family evpn
    # - vrf RED ip bgp neighbor 1.1.1.1 activate-evpn

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_bgp_address_family:
        running_config: |
          ip bgp address-family evpn
          ip bgp neighbor 1.1.1.1 activate-evpn
        state: parsed

    # Value returned as parsed
    # ------------------------
    # address_family:
    #   - afi: l2vpn
    #     safi: evpn
    #     neighbors:
    #       - neighbor_address: 1.1.1.1
    #         activate: true

    - name: Remove the EVPN address family
      ale.aos8.aos8_bgp_address_family:
        config:
          address_family:
            - afi: l2vpn
              safi: evpn
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip bgp neighbor 10.10.10.21 activate-evpn
    # no ip bgp address-family evpn

    - name: Remove every address family
      ale.aos8.aos8_bgp_address_family:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip bgp address-family evpn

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip bgp address-family evpn", "ip bgp neighbor 10.10.10.21 activate-evpn", "ip bgp neighbor 10.10.10.22 activate-evpn"]``
   * - ``gathered``
     - dict
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - dict
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``{"address_family": [{"afi": "l2vpn", "neighbors": [{"activate": true, "neighbor_address": "1.1.1.1"}], "safi": "evpn"}]}``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf RED ip bgp address-family evpn", "vrf RED ip bgp neighbor 1.1.1.1 activate-evpn"]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
