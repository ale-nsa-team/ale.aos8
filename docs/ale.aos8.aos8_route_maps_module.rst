.. _ale.aos8.aos8_route_maps_module:

ale.aos8.aos8_route_maps
************************

**Resource module to configure route maps**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages route maps on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8. A route map selects routes, and can change them, when they are redistributed from one protocol to another, imported by a VRF or exported by it.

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
     - A list of route maps.
   * - – ``entries``
     - list / elements=dict
     -
     - The sequences of the route map.
   * - – – ``action``
     - str
     - ``permit``, ``deny``
     - ``permit`` selects the routes that match, ``deny`` filters them. A new sequence has ``permit`` when it is left out.
   * - – – ``match``
     - dict
     -
     - What the routes must have. AOS takes every route when it is left out.
   * - – – – ``interfaces``
     - list / elements=str
     -
     - Names of the IPv4 interfaces of the routes.
   * - – – – ``ip``
     - dict
     -
     - Matches the IPv4 routes by address or by next hop.
   * - – – – – ``address``
     - dict
     -
     - The destination of the route.
   * - – – – – – ``prefix_lists``
     - list / elements=str
     -
     - Names of IPv4 prefix lists.
   * - – – – – – ``prefixes``
     - list / elements=dict
     -
     - Prefixes given without a prefix list.
   * - – – – – – – ``action``
     - str
     - ``permit``, ``deny``
     - What a route that matches gets. The default value is ``permit``.
   * - – – – – – – ``aggregate``
     - bool
     -
     - Announces the prefix as one route when there is a route for it or for one of its subnets.
   * - – – – – – – ``le``
     - int
     -
     - ``32`` selects the prefix and all its subnets. When it is left out, only this exact route is selected.
   * - – – – – – – ``prefix``
     - str / **required**
     -
     - Address and prefix length.
   * - – – – – ``next_hop``
     - dict
     -
     - The next hop of the route.
   * - – – – – – ``prefix_lists``
     - list / elements=str
     -
     - Names of IPv4 prefix lists. AOS accepts only lists where every prefix is selected with its subnets.
   * - – – – – – ``prefixes``
     - list / elements=dict
     -
     - Prefixes given without a prefix list. The addresses of the prefix are selected.
   * - – – – – – – ``action``
     - str
     - ``permit``, ``deny``
     - What a route with this next hop gets. The default value is ``permit``.
   * - – – – – – – ``prefix``
     - str / **required**
     -
     - Address and prefix length.
   * - – – – ``ipv6``
     - dict
     -
     - Matches the IPv6 routes by address or by next hop.
   * - – – – – ``address``
     - dict
     -
     - The destination of the route.
   * - – – – – – ``prefix_lists``
     - list / elements=str
     -
     - Names of IPv6 prefix lists.
   * - – – – – – ``prefixes``
     - list / elements=dict
     -
     - Prefixes given without a prefix list.
   * - – – – – – – ``action``
     - str
     - ``permit``, ``deny``
     - What a route that matches gets. The default value is ``permit``.
   * - – – – – – – ``aggregate``
     - bool
     -
     - Announces the prefix as one route when there is a route for it or for one of its subnets.
   * - – – – – – – ``le``
     - int
     -
     - ``128`` selects the prefix and all its subnets. When it is left out, only this exact route is selected.
   * - – – – – – – ``prefix``
     - str / **required**
     -
     - Address and prefix length.
   * - – – – – ``next_hop``
     - dict
     -
     - The next hop of the route.
   * - – – – – – ``prefix_lists``
     - list / elements=str
     -
     - Names of IPv6 prefix lists. AOS accepts only lists where every prefix is selected with its subnets.
   * - – – – – – ``prefixes``
     - list / elements=dict
     -
     - Prefixes given without a prefix list. The addresses of the prefix are selected.
   * - – – – – – – ``action``
     - str
     - ``permit``, ``deny``
     - What a route with this next hop gets. The default value is ``permit``.
   * - – – – – – – ``prefix``
     - str / **required**
     -
     - Address and prefix length.
   * - – – – ``ipv6_interfaces``
     - list / elements=str
     -
     - Names of the IPv6 interfaces of the routes.
   * - – – – ``metrics``
     - list / elements=dict
     -
     - Metrics of the routes.
   * - – – – – ``deviation``
     - int
     -
     - Highest difference with the value. The default value is ``0``.
   * - – – – – ``value``
     - int / **required**
     -
     - Value of the metric.
   * - – – – ``route_names``
     - list / elements=str
     -
     - Names of static routes.
   * - – – – ``route_types``
     - list / elements=str
     - ``internal``, ``external``, ``type-1``, ``type-2``, ``level-1``, ``level-2``
     - Types of the routes.
   * - – – – ``source_protocol``
     - list / elements=str
     - ``local``, ``static``, ``rip``, ``ospf``, ``isis``, ``bgp``
     - Protocols that the routes come from.
   * - – – – ``tags``
     - list / elements=int
     -
     - Tags of the routes.
   * - – – ``sequence``
     - int / **required**
     -
     - Number of the sequence, from 1 to 100. AOS reads them in this order.
   * - – – ``set``
     - dict
     -
     - What the route map changes in the routes.
   * - – – – ``community``
     - dict
     -
     - The BGP communities of the route.
   * - – – – – ``number``
     - list / elements=str
     -
     - The communities, as in ``65000:100``.
   * - – – – ``ip``
     - dict
     -
     - The next hop of IPv4 routes.
   * - – – – – ``next_hop``
     - dict
     -
     - The next hop.
   * - – – – – – ``address``
     - str
     -
     - IPv4 address.
   * - – – – ``ipv6``
     - dict
     -
     - The next hop of IPv6 routes.
   * - – – – – ``next_hop``
     - dict
     -
     - The next hop.
   * - – – – – – ``address``
     - str
     -
     - IPv6 address.
   * - – – – ``level``
     - str
     - ``level-1``, ``level-2``, ``level-1-2``
     - IS-IS level.
   * - – – – ``local_preference``
     - int
     -
     - BGP local preference.
   * - – – – ``metric``
     - dict
     -
     - The metric of the route.
   * - – – – – ``effect``
     - str
     - ``add``, ``subtract``, ``replace``, ``none``
     - How the value is used. A new metric has ``replace`` when it is left out. With ``none``, the route keeps its metric.
   * - – – – – ``value``
     - int
     -
     - Value of the metric. AOS does not accept ``0``.
   * - – – – ``metric_type``
     - str
     - ``internal``, ``external``, ``type-1``, ``type-2``
     - Type of the metric.
   * - – – – ``tag``
     - int
     -
     - Tag of the route.
   * - – ``route_map``
     - str / **required**
     -
     - Name of the route map, 20 characters at most.
   * - – ``vrf``
     - str
     -
     - Name of the VRF. The default VRF is used when it is left out.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot ip-routing`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given sequences, and the given match and set lines to the sequences that exist. The entries of a list are added to the ones on the switch. ``replaced`` makes each given route map match the task exactly. Its other sequences and lines are removed. ``overridden`` does the same, and removes the route maps that are not in the task, in every VRF. ``deleted`` removes the given route maps, or only the given sequences with ``config[].entries``. Without ``config``, every route map is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- Create the VRF first, then the prefix lists, the route maps, and what uses the route maps. Remove them in the opposite order. ``ale.aos8.aos8_prefix_lists`` manages the prefix lists.
- The prefix lists of a route map must exist. AOS refuses to remove a prefix list that a route map uses, and a route map that is in use.
- A sequence changes in place. Its new lines are added before the other ones are removed.

Examples
--------

.. code-block:: yaml

    - name: Announce the server networks to the campus with a metric
      ale.aos8.aos8_route_maps:
        config:
          - route_map: DC-TO-WAN
            entries:
              - sequence: 10
                action: permit
                match:
                  ip:
                    address:
                      prefix_lists:
                        - DC-SUBNETS
                set:
                  metric:
                    value: 10
                    effect: replace
          - vrf: RED
            route_map: BL-EXPORT
            entries:
              - sequence: 10
                action: deny
                match:
                  ip:
                    address:
                      prefix_lists:
                        - DC-SUBNETS
              - sequence: 20
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip route-map "DC-TO-WAN" sequence-number 10 action permit
    # ip route-map "DC-TO-WAN" sequence-number 10 match ip-address "DC-SUBNETS"
    # ip route-map "DC-TO-WAN" sequence-number 10 set metric 10 effect replace
    # vrf RED ip route-map "BL-EXPORT" sequence-number 10 action deny
    # vrf RED ip route-map "BL-EXPORT" sequence-number 10 match ip-address "DC-SUBNETS"
    # vrf RED ip route-map "BL-EXPORT" sequence-number 20 action permit

    - name: Change the metric (the other lines stay)
      ale.aos8.aos8_route_maps:
        config:
          - route_map: DC-TO-WAN
            entries:
              - sequence: 10
                set:
                  metric:
                    value: 100
                  tag: 7
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip route-map "DC-TO-WAN" sequence-number 10 set metric 100 effect replace
    # ip route-map "DC-TO-WAN" sequence-number 10 set tag 7

    - name: Read the route maps from the switch
      ale.aos8.aos8_route_maps:
        state: gathered

    - name: Make a route map match the task exactly
      ale.aos8.aos8_route_maps:
        config:
          - route_map: DC-TO-WAN
            entries:
              - sequence: 20
                action: permit
                match:
                  source_protocol:
                    - bgp
                  ip:
                    address:
                      prefixes:
                        - prefix: 10.4.0.0/16
                          le: 32
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # ip route-map "DC-TO-WAN" sequence-number 20 action permit
    # ip route-map "DC-TO-WAN" sequence-number 20 match ip-address 10.4.0.0/16 redist-control all-subnets permit
    # ip route-map "DC-TO-WAN" sequence-number 20 match protocol bgp
    # no ip route-map "DC-TO-WAN" sequence-number 10

    - name: Keep only this route map, in every VRF
      ale.aos8.aos8_route_maps:
        config:
          - vrf: RED
            route_map: BL-EXPORT
            entries:
              - sequence: 10
                action: permit
                match:
                  ip:
                    address:
                      prefix_lists:
                        - DC-SUBNETS
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # vrf RED ip route-map "BL-EXPORT" sequence-number 10 action permit
    # vrf RED no ip route-map "BL-EXPORT" sequence-number 20
    # no ip route-map "DC-TO-WAN"

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_route_maps:
        config:
          - vrf: default
            route_map: STATIC
            entries:
              - sequence: 10
                match:
                  source_protocol:
                    - static
                  tags:
                    - 100
                set:
                  metric_type: type-1
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip route-map "STATIC" sequence-number 10 action permit
    # - ip route-map "STATIC" sequence-number 10 match protocol static
    # - ip route-map "STATIC" sequence-number 10 match tag 100
    # - ip route-map "STATIC" sequence-number 10 set metric-type external type1

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_route_maps:
        running_config: |
          ip route-map "DC-TO-WAN" sequence-number 10 action permit
          ip route-map "DC-TO-WAN" sequence-number 10 match ip-address "DC-SUBNETS"
          ip route-map "DC-TO-WAN" sequence-number 10 set metric 10 effect replace
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - route_map: DC-TO-WAN
    #   entries:
    #     - sequence: 10
    #       action: permit
    #       match:
    #         ip:
    #           address:
    #             prefix_lists:
    #               - DC-SUBNETS
    #       set:
    #         metric:
    #           value: 10
    #           effect: replace

    - name: Remove a route map
      ale.aos8.aos8_route_maps:
        config:
          - vrf: RED
            route_map: BL-EXPORT
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED no ip route-map "BL-EXPORT"

    - name: Remove every route map
      ale.aos8.aos8_route_maps:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip route-map "DC-TO-WAN"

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip route-map \"DC-TO-WAN\" sequence-number 10 action permit", "ip route-map \"DC-TO-WAN\" sequence-number 10 match ip-address \"DC-SUBNETS\"", "ip route-map \"DC-TO-WAN\" sequence-number 10 set metric 10 effect replace", "vrf RED ip route-map \"BL-EXPORT\" sequence-number 10 action deny", "vrf RED ip route-map \"BL-EXPORT\" sequence-number 10 match ip-address \"DC-SUBNETS\"", "vrf RED ip route-map \"BL-EXPORT\" sequence-number 20 action permit"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"entries": [{"action": "permit", "match": {"ip": {"address": {"prefix_lists": ["DC-SUBNETS"]}}}, "sequence": 10, "set": {"metric": {"effect": "replace", "value": 10}}}], "route_map": "DC-TO-WAN"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["ip route-map \"STATIC\" sequence-number 10 action permit", "ip route-map \"STATIC\" sequence-number 10 match protocol static", "ip route-map \"STATIC\" sequence-number 10 match tag 100", "ip route-map \"STATIC\" sequence-number 10 set metric-type external type1"]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
