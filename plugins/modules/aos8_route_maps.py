#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_route_maps
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_route_maps
short_description: Resource module to configure route maps
description:
  - This module manages route maps on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8. A
    route map selects routes, and can change them, when they are redistributed from one protocol to
    another, imported by a VRF or exported by it.
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - Create the VRF first, then the prefix lists, the route maps, and what uses the route maps. Remove
    them in the opposite order. M(ale.aos8.aos8_prefix_lists) manages the prefix lists.
  - The prefix lists of a route map must exist. AOS refuses to remove a prefix list that a route map
    uses, and a route map that is in use.
  - A sequence changes in place. Its new lines are added before the other ones are removed.
options:
  config:
    description:
      - A list of route maps.
    type: list
    elements: dict
    suboptions:
      vrf:
        description:
          - Name of the VRF. The default VRF is used when it is left out.
        type: str
      route_map:
        description:
          - Name of the route map, 20 characters at most.
        type: str
        required: true
      entries:
        description:
          - The sequences of the route map.
        type: list
        elements: dict
        suboptions:
          sequence:
            description:
              - Number of the sequence, from 1 to 100. AOS reads them in this order.
            type: int
            required: true
          action:
            description:
              - V(permit) selects the routes that match, V(deny) filters them. A new sequence has V(permit)
                when it is left out.
            type: str
            choices:
              - permit
              - deny
          match:
            description:
              - What the routes must have. AOS takes every route when it is left out.
            type: dict
            suboptions:
              ip:
                description:
                  - Matches the IPv4 routes by address or by next hop.
                type: dict
                suboptions:
                  address:
                    description:
                      - The destination of the route.
                    type: dict
                    suboptions:
                      prefix_lists:
                        description:
                          - Names of IPv4 prefix lists.
                        type: list
                        elements: str
                      prefixes:
                        description:
                          - Prefixes given without a prefix list.
                        type: list
                        elements: dict
                        suboptions:
                          prefix:
                            description:
                              - Address and prefix length.
                            type: str
                            required: true
                          action:
                            description:
                              - What a route that matches gets. The default value is V(permit).
                            type: str
                            choices:
                              - permit
                              - deny
                          le:
                            description:
                              - V(32) selects the prefix and all its subnets. When it is left out, only
                                this exact route is selected.
                            type: int
                          aggregate:
                            description:
                              - Announces the prefix as one route when there is a route for it or for
                                one of its subnets.
                            type: bool
                  next_hop:
                    description:
                      - The next hop of the route.
                    type: dict
                    suboptions:
                      prefix_lists:
                        description:
                          - Names of IPv4 prefix lists. AOS accepts only lists where every prefix is
                            selected with its subnets.
                        type: list
                        elements: str
                      prefixes:
                        description:
                          - Prefixes given without a prefix list. The addresses of the prefix are selected.
                        type: list
                        elements: dict
                        suboptions:
                          prefix:
                            description:
                              - Address and prefix length.
                            type: str
                            required: true
                          action:
                            description:
                              - What a route with this next hop gets. The default value is V(permit).
                            type: str
                            choices:
                              - permit
                              - deny
              ipv6:
                description:
                  - Matches the IPv6 routes by address or by next hop.
                type: dict
                suboptions:
                  address:
                    description:
                      - The destination of the route.
                    type: dict
                    suboptions:
                      prefix_lists:
                        description:
                          - Names of IPv6 prefix lists.
                        type: list
                        elements: str
                      prefixes:
                        description:
                          - Prefixes given without a prefix list.
                        type: list
                        elements: dict
                        suboptions:
                          prefix:
                            description:
                              - Address and prefix length.
                            type: str
                            required: true
                          action:
                            description:
                              - What a route that matches gets. The default value is V(permit).
                            type: str
                            choices:
                              - permit
                              - deny
                          le:
                            description:
                              - V(128) selects the prefix and all its subnets. When it is left out,
                                only this exact route is selected.
                            type: int
                          aggregate:
                            description:
                              - Announces the prefix as one route when there is a route for it or for
                                one of its subnets.
                            type: bool
                  next_hop:
                    description:
                      - The next hop of the route.
                    type: dict
                    suboptions:
                      prefix_lists:
                        description:
                          - Names of IPv6 prefix lists. AOS accepts only lists where every prefix is
                            selected with its subnets.
                        type: list
                        elements: str
                      prefixes:
                        description:
                          - Prefixes given without a prefix list. The addresses of the prefix are selected.
                        type: list
                        elements: dict
                        suboptions:
                          prefix:
                            description:
                              - Address and prefix length.
                            type: str
                            required: true
                          action:
                            description:
                              - What a route with this next hop gets. The default value is V(permit).
                            type: str
                            choices:
                              - permit
                              - deny
              interfaces:
                description:
                  - Names of the IPv4 interfaces of the routes.
                type: list
                elements: str
              ipv6_interfaces:
                description:
                  - Names of the IPv6 interfaces of the routes.
                type: list
                elements: str
              metrics:
                description:
                  - Metrics of the routes.
                type: list
                elements: dict
                suboptions:
                  value:
                    description:
                      - Value of the metric.
                    type: int
                    required: true
                  deviation:
                    description:
                      - Highest difference with the value. The default value is V(0).
                    type: int
              route_types:
                description:
                  - Types of the routes.
                type: list
                elements: str
                choices:
                  - internal
                  - external
                  - type-1
                  - type-2
                  - level-1
                  - level-2
              source_protocol:
                description:
                  - Protocols that the routes come from.
                type: list
                elements: str
                choices:
                  - local
                  - static
                  - rip
                  - ospf
                  - isis
                  - bgp
              tags:
                description:
                  - Tags of the routes.
                type: list
                elements: int
              route_names:
                description:
                  - Names of static routes.
                type: list
                elements: str
          set:
            description:
              - What the route map changes in the routes.
            type: dict
            suboptions:
              metric:
                description:
                  - The metric of the route.
                type: dict
                suboptions:
                  value:
                    description:
                      - Value of the metric. AOS does not accept V(0).
                    type: int
                  effect:
                    description:
                      - How the value is used. A new metric has V(replace) when it is left out. With
                        V(none), the route keeps its metric.
                    type: str
                    choices:
                      - add
                      - subtract
                      - replace
                      - none
              metric_type:
                description:
                  - Type of the metric.
                type: str
                choices:
                  - internal
                  - external
                  - type-1
                  - type-2
              tag:
                description:
                  - Tag of the route.
                type: int
              community:
                description:
                  - The BGP communities of the route.
                type: dict
                suboptions:
                  number:
                    description:
                      - The communities, as in V(65000:100).
                    type: list
                    elements: str
              local_preference:
                description:
                  - BGP local preference.
                type: int
              level:
                description:
                  - IS-IS level.
                type: str
                choices:
                  - level-1
                  - level-2
                  - level-1-2
              ip:
                description:
                  - The next hop of IPv4 routes.
                type: dict
                suboptions:
                  next_hop:
                    description:
                      - The next hop.
                    type: dict
                    suboptions:
                      address:
                        description:
                          - IPv4 address.
                        type: str
              ipv6:
                description:
                  - The next hop of IPv6 routes.
                type: dict
                suboptions:
                  next_hop:
                    description:
                      - The next hop.
                    type: dict
                    suboptions:
                      address:
                        description:
                          - IPv6 address.
                        type: str
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot ip-routing) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given sequences, and the given match and set lines to the sequences that
        exist. The entries of a list are added to the ones on the switch.
      - C(replaced) makes each given route map match the task exactly. Its other sequences and lines
        are removed.
      - C(overridden) does the same, and removes the route maps that are not in the task, in every VRF.
      - C(deleted) removes the given route maps, or only the given sequences with O(config[].entries).
        Without O(config), every route map is removed.
      - C(gathered) reads the configuration from the switch and returns it as RV(gathered). Nothing
        is changed.
      - C(rendered) returns the commands for the given configuration as RV(rendered), without connecting
        to the switch.
      - C(parsed) converts the text given in O(running_config) into structured data, returned as RV(parsed),
        without connecting to the switch.
    type: str
    choices:
      - merged
      - replaced
      - overridden
      - deleted
      - gathered
      - rendered
      - parsed
    default: merged
"""

EXAMPLES = r"""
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
"""

RETURN = r"""
---
before:
  description: The configuration found on the switch before the module ran.
  returned: when O(state) is C(merged) or C(replaced) or C(overridden) or C(deleted)
  type: list
  elements: dict
  sample: The configuration in the format of the O(config) option.
after:
  description: The configuration found on the switch after the module ran.
  returned: when the module changed the switch
  type: list
  elements: dict
  sample: The configuration in the format of the O(config) option.
commands:
  description: The commands sent to the switch. In check mode, the commands that would be sent.
  returned: when O(state) is C(merged) or C(replaced) or C(overridden) or C(deleted)
  type: list
  elements: str
  sample:
    - ip route-map "DC-TO-WAN" sequence-number 10 action permit
    - ip route-map "DC-TO-WAN" sequence-number 10 match ip-address "DC-SUBNETS"
    - ip route-map "DC-TO-WAN" sequence-number 10 set metric 10 effect replace
    - vrf RED ip route-map "BL-EXPORT" sequence-number 10 action deny
    - vrf RED ip route-map "BL-EXPORT" sequence-number 10 match ip-address "DC-SUBNETS"
    - vrf RED ip route-map "BL-EXPORT" sequence-number 20 action permit
gathered:
  description: The configuration read from the switch.
  returned: when O(state) is C(gathered)
  type: list
  elements: dict
  sample: The configuration in the format of the O(config) option.
parsed:
  description: The structured data built from O(running_config).
  returned: when O(state) is C(parsed)
  type: list
  elements: dict
  sample:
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
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - ip route-map "STATIC" sequence-number 10 action permit
    - ip route-map "STATIC" sequence-number 10 match protocol static
    - ip route-map "STATIC" sequence-number 10 match tag 100
    - ip route-map "STATIC" sequence-number 10 set metric-type external type1
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.route_maps.route_maps import (
    RouteMapsArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.route_maps.route_maps import (
    RouteMaps,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=RouteMapsArgs.argument_spec,
        mutually_exclusive=[["config", "running_config"]],
        required_if=[
            ["state", "merged", ["config"]],
            ["state", "replaced", ["config"]],
            ["state", "overridden", ["config"]],
            ["state", "rendered", ["config"]],
            ["state", "parsed", ["running_config"]],
        ],
        supports_check_mode=True,
    )

    result = RouteMaps(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
