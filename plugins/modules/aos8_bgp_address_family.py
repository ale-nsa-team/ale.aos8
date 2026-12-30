#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_bgp_address_family
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_bgp_address_family
short_description: Resource module to configure the address families of BGP
description:
  - 'This module manages the address families of BGP on Alcatel-Lucent Enterprise OmniSwitch devices
    running AOS 8: the routes that BGP announces with IPv4, the IPv4 settings of the neighbors, and
    the EVPN address family.'
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The neighbors must exist, and BGP must be loaded in the VRF. M(ale.aos8.aos8_bgp_global) does both.
  - AOS changes the EVPN address family and O(config.address_family[].maximum_paths) only while BGP
    is disabled. The module does not disable BGP, because it stops every BGP session. For a new configuration,
    create the neighbors first, then the address families, and give O(ale.aos8.aos8_bgp_global#module:config.admin_state=enable)
    in a last task.
  - The route maps of the neighbors, the prefix lists and the AS path lists are the ones of the BGP
    policies, as in C(ip bgp policy route-map). They must exist, and M(ale.aos8.aos8_config) can create
    them. The route map of a redistribution is another one, which M(ale.aos8.aos8_route_maps) creates.
  - AOS restarts the session of a neighbor when O(config.address_family[].neighbors[].next_hop_self),
    O(config.address_family[].neighbors[].remove_private_as) or O(config.address_family[].neighbors[].maximum_prefix)
    changes.
  - AOS has one value of O(config.address_family[].neighbors[].allowas_in), O(config.address_family[].neighbors[].next_hop_self)
    and the other settings of a neighbor, whatever the address family. They are in C(ipv4) here.
options:
  config:
    description:
      - The address families of BGP.
    type: dict
    suboptions:
      address_family:
        description:
          - The address families, for each VRF.
        type: list
        elements: dict
        suboptions:
          afi:
            description:
              - Address family. V(ipv4) is for the IPv4 routes and V(l2vpn) for EVPN.
            type: str
            required: true
            choices:
              - ipv4
              - l2vpn
          safi:
            description:
              - Subsequent address family. It is V(unicast) with V(ipv4) and V(evpn) with V(l2vpn),
                also when it is left out.
            type: str
            choices:
              - unicast
              - evpn
          vrf:
            description:
              - Name of the VRF. The default VRF is used when it is left out.
            type: str
          redistribute:
            description:
              - Routes of other protocols that BGP announces.
              - Only for O(config.address_family[].afi=ipv4).
            type: list
            elements: dict
            suboptions:
              protocol:
                description:
                  - Where the routes come from. V(local) is for the networks of the IP interfaces. V(import)
                    is for the routes that the VRF imports from another VRF, from EVPN or from SPB.
                type: str
                required: true
                choices:
                  - local
                  - static
                  - rip
                  - ospf
                  - isis
                  - spb-mgmt
                  - import
              route_map:
                description:
                  - Name of the route map that selects the routes. Every route is announced when it
                    is left out. M(ale.aos8.aos8_route_maps) creates it.
                type: str
              admin_state:
                description:
                  - Administrative state of the redistribution. A new one is enabled.
                type: str
                choices:
                  - enable
                  - disable
          networks:
            description:
              - Networks that BGP announces when the switch has a route to them.
              - Only for O(config.address_family[].afi=ipv4).
            type: list
            elements: dict
            suboptions:
              prefix:
                description:
                  - The network, as in V(203.0.113.0/24).
                type: str
                required: true
              admin_state:
                description:
                  - Administrative state of the network. A new one is enabled.
                type: str
                choices:
                  - enable
                  - disable
              community:
                description:
                  - Community of the route, as in V(65001:100), or V(no-export), V(no-advertise) or
                    V(no-export-subconfed). The default value is V(none).
                type: str
              local_preference:
                description:
                  - Local preference of the route. The default value is 0, for the one of BGP.
                type: int
              metric:
                description:
                  - Metric of the route, the multi-exit discriminator. The default value is 0, for none.
                type: int
          aggregate_address:
            description:
              - Networks that BGP announces in place of the smaller ones that they contain.
              - Only for O(config.address_family[].afi=ipv4).
            type: list
            elements: dict
            suboptions:
              prefix:
                description:
                  - The network, as in V(203.0.112.0/22).
                type: str
                required: true
              as_set:
                description:
                  - Gives the aggregate the autonomous systems of the routes that it contains. The default
                    value is V(false).
                type: bool
              summary_only:
                description:
                  - Announces only the aggregate, and not the routes that it contains. The default value
                    is V(false).
                type: bool
              admin_state:
                description:
                  - Administrative state of the aggregate. A new one is enabled.
                type: str
                choices:
                  - enable
                  - disable
              community:
                description:
                  - Community of the route, as in V(65001:100), or V(no-export), V(no-advertise) or
                    V(no-export-subconfed). The default value is V(none).
                type: str
              local_preference:
                description:
                  - Local preference of the route. The default value is 0, for the one of BGP.
                type: int
              metric:
                description:
                  - Metric of the route, the multi-exit discriminator. The default value is 0, for none.
                type: int
          maximum_paths:
            description:
              - Uses every path of the same cost to a network. The default value is V(false).
              - Only for O(config.address_family[].afi=ipv4).
            type: bool
          dampening:
            description:
              - Stops the announcement of routes that go up and down too often.
              - Only for O(config.address_family[].afi=ipv4).
            type: dict
            suboptions:
              set:
                description:
                  - Enables the dampening. It is enabled too when one of the other options is given.
                type: bool
              half_life:
                description:
                  - Time after which the penalty of a route is divided by two, in seconds. The default
                    value is 300.
                type: int
              reuse:
                description:
                  - Penalty under which a route is announced again. The default value is 200.
                type: int
              suppress:
                description:
                  - Penalty over which a route is no longer announced. The default value is 300.
                type: int
              max_suppress_time:
                description:
                  - Longest time without announcement, in seconds. The default value is 1800.
                type: int
          neighbors:
            description:
              - The neighbors that use the address family.
            type: list
            elements: dict
            suboptions:
              neighbor_address:
                description:
                  - IPv4 address of the neighbor.
                type: str
                required: true
              activate:
                description:
                  - Activates the address family for the neighbor. With V(l2vpn), a neighbor that is
                    given without this option is activated. With V(ipv4), AOS activates every neighbor.
                type: bool
              route_map:
                description:
                  - Route maps of the BGP policies that select and change the routes.
                  - Only for O(config.address_family[].afi=ipv4).
                type: dict
                suboptions:
                  inbound:
                    description:
                      - Name of the one for the routes that the neighbor sends, without a space.
                    type: str
                  outbound:
                    description:
                      - Name of the one for the routes that the neighbor receives, without a space.
                    type: str
              prefix_list:
                description:
                  - Prefix lists of the BGP policies that select the routes.
                  - Only for O(config.address_family[].afi=ipv4).
                type: dict
                suboptions:
                  inbound:
                    description:
                      - Name of the one for the routes that the neighbor sends, without a space.
                    type: str
                  outbound:
                    description:
                      - Name of the one for the routes that the neighbor receives, without a space.
                    type: str
              filter_list:
                description:
                  - AS path lists of the BGP policies that select the routes.
                  - Only for O(config.address_family[].afi=ipv4).
                type: dict
                suboptions:
                  inbound:
                    description:
                      - Name of the one for the routes that the neighbor sends, without a space.
                    type: str
                  outbound:
                    description:
                      - Name of the one for the routes that the neighbor receives, without a space.
                    type: str
              next_hop_self:
                description:
                  - Announces the routes with the switch as the next hop. The default value is V(false).
                  - Only for O(config.address_family[].afi=ipv4).
                type: bool
              default_originate:
                description:
                  - Announces a default route to the neighbor. The default value is V(false).
                  - Only for O(config.address_family[].afi=ipv4).
                type: bool
              maximum_prefix:
                description:
                  - Highest number of routes that the neighbor can send. The session restarts when it
                    sends more. The default value is 5000.
                  - Only for O(config.address_family[].afi=ipv4).
                type: int
              soft_reconfiguration:
                description:
                  - Keeps the routes of the neighbor before the policies, so that a new policy does
                    not restart the session. The default value is V(true).
                  - Only for O(config.address_family[].afi=ipv4).
                type: bool
              remove_private_as:
                description:
                  - Removes the private autonomous system numbers from the routes sent to the neighbor.
                    The default value is V(false).
                  - Only for O(config.address_family[].afi=ipv4).
                type: bool
              allowas_in:
                description:
                  - Number of times that the routes of the neighbor can contain the autonomous system
                    number of the switch. They are refused when it is left out.
                  - Only for O(config.address_family[].afi=ipv4).
                type: int
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot bgp) from the switch, and of C(show configuration
        snapshot ip-routing) for O(config.address_family[].redistribute).
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the options that are given.
      - C(replaced) makes each given address family match the task exactly. What is not in the task
        is removed or goes back to its default value.
      - C(overridden) does the same, and removes the configuration of the address families that are
        not in the task, in every VRF.
      - C(deleted) removes the configuration of the given address families, for every neighbor. Without
        O(config), this is done for every address family. The neighbors stay.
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
"""

RETURN = r"""
---
before:
  description: The configuration found on the switch before the module ran.
  returned: when O(state) is C(merged) or C(replaced) or C(overridden) or C(deleted)
  type: dict
  sample: The configuration in the format of the O(config) option.
after:
  description: The configuration found on the switch after the module ran.
  returned: when the module changed the switch
  type: dict
  sample: The configuration in the format of the O(config) option.
commands:
  description: The commands sent to the switch. In check mode, the commands that would be sent.
  returned: when O(state) is C(merged) or C(replaced) or C(overridden) or C(deleted)
  type: list
  elements: str
  sample:
    - ip bgp aggregate-address 10.60.0.0 255.252.0.0
    - ip bgp aggregate-address 10.60.0.0 255.252.0.0 summary-only
    - ip bgp aggregate-address 10.60.0.0 255.252.0.0 admin-state enable
    - ip bgp network 10.50.0.0 255.255.0.0
    - ip bgp network 10.50.0.0 255.255.0.0 community 65001:100
    - ip bgp network 10.50.0.0 255.255.0.0 metric 50
    - ip bgp network 10.50.0.0 255.255.0.0 admin-state enable
    - ip redist local into bgp route-map "RM VAL" admin-state enable
    - ip redist static into bgp all-routes admin-state enable
    - vrf RED ip redist import into bgp all-routes admin-state enable
gathered:
  description: The configuration read from the switch.
  returned: when O(state) is C(gathered)
  type: dict
  sample: The configuration in the format of the O(config) option.
parsed:
  description: The structured data built from O(running_config).
  returned: when O(state) is C(parsed)
  type: dict
  sample:
    address_family:
      - afi: l2vpn
        safi: evpn
        neighbors:
          - neighbor_address: 1.1.1.1
            activate: true
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vrf RED ip bgp address-family evpn
    - vrf RED ip bgp neighbor 1.1.1.1 activate-evpn
    - vrf RED ip bgp neighbor 1.1.1.1 next-hop-self
    - vrf RED ip redist local into bgp all-routes admin-state enable
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.bgp_address_family.bgp_address_family import (
    BgpAddressFamilyArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.bgp_address_family.bgp_address_family import (
    BgpAddressFamily,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=BgpAddressFamilyArgs.argument_spec,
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

    result = BgpAddressFamily(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
