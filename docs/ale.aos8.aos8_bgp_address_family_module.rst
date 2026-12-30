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

- This module manages the address families of BGP on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8: the routes that BGP announces with IPv4, the IPv4 settings of the neighbors, and the EVPN address family.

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
     - ``ipv4``, ``l2vpn``
     - Address family. ``ipv4`` is for the IPv4 routes and ``l2vpn`` for EVPN.
   * - – – ``aggregate_address``
     - list / elements=dict
     -
     - Networks that BGP announces in place of the smaller ones that they contain. Only for ``config.address_family[].afi=ipv4``.
   * - – – – ``admin_state``
     - str
     - ``enable``, ``disable``
     - Administrative state of the aggregate. A new one is enabled.
   * - – – – ``as_set``
     - bool
     -
     - Gives the aggregate the autonomous systems of the routes that it contains. The default value is ``false``.
   * - – – – ``community``
     - str
     -
     - Community of the route, as in ``65001:100``, or ``no-export``, ``no-advertise`` or ``no-export-subconfed``. The default value is ``none``.
   * - – – – ``local_preference``
     - int
     -
     - Local preference of the route. The default value is 0, for the one of BGP.
   * - – – – ``metric``
     - int
     -
     - Metric of the route, the multi-exit discriminator. The default value is 0, for none.
   * - – – – ``prefix``
     - str / **required**
     -
     - The network, as in ``203.0.112.0/22``.
   * - – – – ``summary_only``
     - bool
     -
     - Announces only the aggregate, and not the routes that it contains. The default value is ``false``.
   * - – – ``dampening``
     - dict
     -
     - Stops the announcement of routes that go up and down too often. Only for ``config.address_family[].afi=ipv4``.
   * - – – – ``half_life``
     - int
     -
     - Time after which the penalty of a route is divided by two, in seconds. The default value is 300.
   * - – – – ``max_suppress_time``
     - int
     -
     - Longest time without announcement, in seconds. The default value is 1800.
   * - – – – ``reuse``
     - int
     -
     - Penalty under which a route is announced again. The default value is 200.
   * - – – – ``set``
     - bool
     -
     - Enables the dampening. It is enabled too when one of the other options is given.
   * - – – – ``suppress``
     - int
     -
     - Penalty over which a route is no longer announced. The default value is 300.
   * - – – ``maximum_paths``
     - bool
     -
     - Uses every path of the same cost to a network. The default value is ``false``. Only for ``config.address_family[].afi=ipv4``.
   * - – – ``neighbors``
     - list / elements=dict
     -
     - The neighbors that use the address family.
   * - – – – ``activate``
     - bool
     -
     - Activates the address family for the neighbor. With ``l2vpn``, a neighbor that is given without this option is activated. With ``ipv4``, AOS activates every neighbor.
   * - – – – ``allowas_in``
     - int
     -
     - Number of times that the routes of the neighbor can contain the autonomous system number of the switch. They are refused when it is left out. Only for ``config.address_family[].afi=ipv4``.
   * - – – – ``default_originate``
     - bool
     -
     - Announces a default route to the neighbor. The default value is ``false``. Only for ``config.address_family[].afi=ipv4``.
   * - – – – ``filter_list``
     - dict
     -
     - AS path lists of the BGP policies that select the routes. Only for ``config.address_family[].afi=ipv4``.
   * - – – – – ``inbound``
     - str
     -
     - Name of the one for the routes that the neighbor sends, without a space.
   * - – – – – ``outbound``
     - str
     -
     - Name of the one for the routes that the neighbor receives, without a space.
   * - – – – ``maximum_prefix``
     - int
     -
     - Highest number of routes that the neighbor can send. The session restarts when it sends more. The default value is 5000. Only for ``config.address_family[].afi=ipv4``.
   * - – – – ``neighbor_address``
     - str / **required**
     -
     - IPv4 address of the neighbor.
   * - – – – ``next_hop_self``
     - bool
     -
     - Announces the routes with the switch as the next hop. The default value is ``false``. Only for ``config.address_family[].afi=ipv4``.
   * - – – – ``prefix_list``
     - dict
     -
     - Prefix lists of the BGP policies that select the routes. Only for ``config.address_family[].afi=ipv4``.
   * - – – – – ``inbound``
     - str
     -
     - Name of the one for the routes that the neighbor sends, without a space.
   * - – – – – ``outbound``
     - str
     -
     - Name of the one for the routes that the neighbor receives, without a space.
   * - – – – ``remove_private_as``
     - bool
     -
     - Removes the private autonomous system numbers from the routes sent to the neighbor. The default value is ``false``. Only for ``config.address_family[].afi=ipv4``.
   * - – – – ``route_map``
     - dict
     -
     - Route maps of the BGP policies that select and change the routes. Only for ``config.address_family[].afi=ipv4``.
   * - – – – – ``inbound``
     - str
     -
     - Name of the one for the routes that the neighbor sends, without a space.
   * - – – – – ``outbound``
     - str
     -
     - Name of the one for the routes that the neighbor receives, without a space.
   * - – – – ``soft_reconfiguration``
     - bool
     -
     - Keeps the routes of the neighbor before the policies, so that a new policy does not restart the session. The default value is ``true``. Only for ``config.address_family[].afi=ipv4``.
   * - – – ``networks``
     - list / elements=dict
     -
     - Networks that BGP announces when the switch has a route to them. Only for ``config.address_family[].afi=ipv4``.
   * - – – – ``admin_state``
     - str
     - ``enable``, ``disable``
     - Administrative state of the network. A new one is enabled.
   * - – – – ``community``
     - str
     -
     - Community of the route, as in ``65001:100``, or ``no-export``, ``no-advertise`` or ``no-export-subconfed``. The default value is ``none``.
   * - – – – ``local_preference``
     - int
     -
     - Local preference of the route. The default value is 0, for the one of BGP.
   * - – – – ``metric``
     - int
     -
     - Metric of the route, the multi-exit discriminator. The default value is 0, for none.
   * - – – – ``prefix``
     - str / **required**
     -
     - The network, as in ``203.0.113.0/24``.
   * - – – ``redistribute``
     - list / elements=dict
     -
     - Routes of other protocols that BGP announces. Only for ``config.address_family[].afi=ipv4``.
   * - – – – ``admin_state``
     - str
     - ``enable``, ``disable``
     - Administrative state of the redistribution. A new one is enabled.
   * - – – – ``protocol``
     - str / **required**
     - ``local``, ``static``, ``rip``, ``ospf``, ``isis``, ``spb-mgmt``, ``import``
     - Where the routes come from. ``local`` is for the networks of the IP interfaces. ``import`` is for the routes that the VRF imports from another VRF, from EVPN or from SPB.
   * - – – – ``route_map``
     - str
     -
     - Name of the route map that selects the routes. Every route is announced when it is left out. ``ale.aos8.aos8_route_maps`` creates it.
   * - – – ``safi``
     - str
     - ``unicast``, ``evpn``
     - Subsequent address family. It is ``unicast`` with ``ipv4`` and ``evpn`` with ``l2vpn``, also when it is left out.
   * - – – ``vrf``
     - str
     -
     - Name of the VRF. The default VRF is used when it is left out.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot bgp`` from the switch, and of ``show configuration snapshot ip-routing`` for ``config.address_family[].redistribute``.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the options that are given. ``replaced`` makes each given address family match the task exactly. What is not in the task is removed or goes back to its default value. ``overridden`` does the same, and removes the configuration of the address families that are not in the task, in every VRF. ``deleted`` removes the configuration of the given address families, for every neighbor. Without ``config``, this is done for every address family. The neighbors stay. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The neighbors must exist, and BGP must be loaded in the VRF. ``ale.aos8.aos8_bgp_global`` does both.
- AOS changes the EVPN address family and ``config.address_family[].maximum_paths`` only while BGP is disabled. The module does not disable BGP, because it stops every BGP session. For a new configuration, create the neighbors first, then the address families, and give ``ale.aos8.aos8_bgp_global#module:config.admin_state=enable`` in a last task.
- The route maps of the neighbors, the prefix lists and the AS path lists are the ones of the BGP policies, as in ``ip bgp policy route-map``. They must exist, and ``ale.aos8.aos8_config`` can create them. The route map of a redistribution is another one, which ``ale.aos8.aos8_route_maps`` creates.
- AOS restarts the session of a neighbor when ``config.address_family[].neighbors[].next_hop_self``, ``config.address_family[].neighbors[].remove_private_as`` or ``config.address_family[].neighbors[].maximum_prefix`` changes.
- AOS has one value of ``config.address_family[].neighbors[].allowas_in``, ``config.address_family[].neighbors[].next_hop_self`` and the other settings of a neighbor, whatever the address family. They are in ``ipv4`` here.

Examples
--------

.. code-block:: yaml

    - name: Announce the routes of other protocols, a network and an aggregate
      ale.aos8.aos8_bgp_address_family:
        config:
          address_family:
            - afi: ipv4
              safi: unicast
              redistribute:
                - protocol: local
                  route_map: RM VAL
                - protocol: static
              networks:
                - prefix: 10.50.0.0/16
                  metric: 50
                  community: 65001:100
              aggregate_address:
                - prefix: 10.60.0.0/14
                  summary_only: true
                  admin_state: enable
            - afi: ipv4
              safi: unicast
              vrf: RED
              redistribute:
                - protocol: import
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp aggregate-address 10.60.0.0 255.252.0.0
    # ip bgp aggregate-address 10.60.0.0 255.252.0.0 summary-only
    # ip bgp aggregate-address 10.60.0.0 255.252.0.0 admin-state enable
    # ip bgp network 10.50.0.0 255.255.0.0
    # ip bgp network 10.50.0.0 255.255.0.0 community 65001:100
    # ip bgp network 10.50.0.0 255.255.0.0 metric 50
    # ip bgp network 10.50.0.0 255.255.0.0 admin-state enable
    # ip redist local into bgp route-map "RM VAL" admin-state enable
    # ip redist static into bgp all-routes admin-state enable
    # vrf RED ip redist import into bgp all-routes admin-state enable

    - name: Change one route and add another one
      ale.aos8.aos8_bgp_address_family:
        config:
          address_family:
            - afi: ipv4
              safi: unicast
              networks:
                - prefix: 10.50.0.0/16
                  metric: 60
                  local_preference: 200
                - prefix: 10.51.0.0/16
                  admin_state: disable
              aggregate_address:
                - prefix: 10.60.0.0/14
                  as_set: true
                  community: no-export
                  local_preference: 300
                  metric: 40
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp aggregate-address 10.60.0.0 255.252.0.0 as-set
    # ip bgp aggregate-address 10.60.0.0 255.252.0.0 community no-export
    # ip bgp aggregate-address 10.60.0.0 255.252.0.0 local-preference 300
    # ip bgp aggregate-address 10.60.0.0 255.252.0.0 metric 40
    # ip bgp network 10.50.0.0 255.255.0.0 local-preference 200
    # ip bgp network 10.50.0.0 255.255.0.0 metric 60
    # ip bgp network 10.51.0.0 255.255.0.0

    - name: Select the routes of a neighbor with the policies of BGP
      ale.aos8.aos8_bgp_address_family:
        config:
          address_family:
            - afi: ipv4
              safi: unicast
              neighbors:
                - neighbor_address: 10.10.10.21
                  route_map:
                    inbound: RMIN
                    outbound: RMOUT
                  prefix_list:
                    inbound: PLIN
                    outbound: PLOUT
                  filter_list:
                    inbound: ASL
                    outbound: ASL
                  next_hop_self: true
                  maximum_prefix: 1000
                - neighbor_address: 10.10.10.22
                  default_originate: true
                  soft_reconfiguration: false
                  remove_private_as: true
                  allowas_in: 1
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp neighbor 10.10.10.21 maximum-prefix 1000
    # ip bgp neighbor 10.10.10.21 next-hop-self
    # ip bgp neighbor 10.10.10.21 in-aspathlist "ASL"
    # ip bgp neighbor 10.10.10.21 out-aspathlist "ASL"
    # ip bgp neighbor 10.10.10.21 in-prefixlist "PLIN"
    # ip bgp neighbor 10.10.10.21 out-prefixlist "PLOUT"
    # ip bgp neighbor 10.10.10.21 route-map "RMIN" in
    # ip bgp neighbor 10.10.10.21 route-map "RMOUT" out
    # ip bgp neighbor 10.10.10.22 allow-as-in 1
    # ip bgp neighbor 10.10.10.22 remove-private-as
    # no ip bgp neighbor 10.10.10.22 soft-reconfiguration
    # ip bgp neighbor 10.10.10.22 default-originate

    - name: Use every path of the same cost, and slow down the routes that are not stable
      ale.aos8.aos8_bgp_address_family:
        config:
          address_family:
            - afi: ipv4
              safi: unicast
              maximum_paths: true
              dampening:
                half_life: 200
                reuse: 150
                suppress: 400
                max_suppress_time: 1000
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bgp maximum-paths
    # ip bgp dampening half-life 200 reuse 150 suppress 400 max-suppress-time 1000
    # ip bgp dampening

    - name: Make the IPv4 address family match the task exactly in the default VRF
      ale.aos8.aos8_bgp_address_family:
        config:
          address_family:
            - afi: ipv4
              safi: unicast
              redistribute:
                - protocol: local
                  route_map: RM VAL
              networks:
                - prefix: 10.50.0.0/16
              neighbors:
                - neighbor_address: 10.10.10.21
                  activate: false
                  next_hop_self: true
        state: replaced

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip redist static into bgp all-routes
    # no ip bgp network 10.51.0.0 255.255.0.0
    # no ip bgp aggregate-address 10.60.0.0 255.252.0.0
    # no ip bgp maximum-paths
    # no ip bgp dampening
    # ip bgp network 10.50.0.0 255.255.0.0 metric 0
    # ip bgp network 10.50.0.0 255.255.0.0 local-preference 0
    # ip bgp network 10.50.0.0 255.255.0.0 community none
    # ip bgp neighbor 10.10.10.21 maximum-prefix 5000
    # ip bgp neighbor 10.10.10.21 in-prefixlist none
    # no ip bgp neighbor 10.10.10.21 route-map in
    # no ip bgp neighbor 10.10.10.21 activate-ipv4
    # no ip bgp neighbor 10.10.10.22 allow-as-in
    # ip bgp neighbor 10.10.10.22 soft-reconfiguration

    - name: Remove the IPv4 configuration of one VRF
      ale.aos8.aos8_bgp_address_family:
        config:
          address_family:
            - afi: ipv4
              safi: unicast
              vrf: RED
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED no ip redist import into bgp all-routes

    - name: Remove the IPv4 configuration of the default VRF
      ale.aos8.aos8_bgp_address_family:
        config:
          address_family:
            - afi: ipv4
              safi: unicast
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip redist local into bgp route-map "RM VAL"
    # no ip bgp network 10.50.0.0 255.255.0.0
    # no ip bgp neighbor 10.10.10.21 next-hop-self
    # ip bgp neighbor 10.10.10.21 activate-ipv4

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
            - afi: ipv4
              safi: unicast
              vrf: RED
              redistribute:
                - protocol: local
              neighbors:
                - neighbor_address: 1.1.1.1
                  next_hop_self: true
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf RED ip bgp address-family evpn
    # - vrf RED ip bgp neighbor 1.1.1.1 activate-evpn
    # - vrf RED ip bgp neighbor 1.1.1.1 next-hop-self
    # - vrf RED ip redist local into bgp all-routes admin-state enable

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip bgp aggregate-address 10.60.0.0 255.252.0.0", "ip bgp aggregate-address 10.60.0.0 255.252.0.0 summary-only", "ip bgp aggregate-address 10.60.0.0 255.252.0.0 admin-state enable", "ip bgp network 10.50.0.0 255.255.0.0", "ip bgp network 10.50.0.0 255.255.0.0 community 65001:100", "ip bgp network 10.50.0.0 255.255.0.0 metric 50", "ip bgp network 10.50.0.0 255.255.0.0 admin-state enable", "ip redist local into bgp route-map \"RM VAL\" admin-state enable", "ip redist static into bgp all-routes admin-state enable", "vrf RED ip redist import into bgp all-routes admin-state enable"]``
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
     - The commands for the given configuration. Sample: ``["vrf RED ip bgp address-family evpn", "vrf RED ip bgp neighbor 1.1.1.1 activate-evpn", "vrf RED ip bgp neighbor 1.1.1.1 next-hop-self", "vrf RED ip redist local into bgp all-routes admin-state enable"]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
