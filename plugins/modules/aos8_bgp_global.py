#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_bgp_global
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_bgp_global
short_description: Resource module to configure BGP and its neighbors
description:
  - 'This module manages BGP on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8: the settings
    of the switch and the neighbors, in the default VRF and in other VRFs.'
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The module loads BGP when it is not loaded.
  - M(ale.aos8.aos8_bgp_address_family) enables the EVPN address family and activates it for the neighbors.
  - 'AOS changes the autonomous system number, the route reflection, the cluster ID and O(config.evpn_interop_vtep_discovery)
    only while BGP is disabled. The module does not stop the sessions by itself: give O(config.admin_state=disable)
    with the change, then enable BGP again.'
  - AOS restarts the session of a neighbor when its autonomous system number, its update source or its
    EBGP multihop changes.
options:
  config:
    description:
      - The configuration of BGP.
    type: dict
    suboptions:
      router_id:
        description:
          - Router ID, written as an IPv4 address. AOS has one router ID in each VRF, for OSPF and BGP.
          - It does not change when it is left out. AOS has no command to remove it, so O(state=deleted)
            keeps it.
        type: str
      as_number:
        description:
          - Autonomous system number of the switch, as in V(65001), or in the dotted form, as in V(1.10).
            The default value of AOS is V(1). With O(state=replaced) and O(state=overridden), it does
            not change when it is left out.
        type: str
      evpn_fabric_as_number:
        description:
          - Autonomous system number of the EVPN fabric.
        type: str
      evpn_interop_vtep_discovery:
        description:
          - Finds the tunnel endpoints of the other switches from their MAC/IP and IP prefix routes,
            for an EVPN fabric with switches of other vendors.
          - It is supported with AOS 8.11.69.R02.
        type: bool
      client_to_client_reflection:
        description:
          - Makes the switch a route reflector.
        type: bool
      cluster_id:
        description:
          - Cluster ID of the route reflector, written as an IPv4 address.
        type: str
      bfd:
        description:
          - BFD for BGP. It must also be enabled on the switch.
        type: bool
      admin_state:
        description:
          - Administrative state of BGP. The default value is V(disable).
        type: str
        choices:
          - enable
          - disable
      neighbors:
        description:
          - The BGP neighbors.
        type: list
        elements: dict
        suboptions:
          neighbor_address:
            description:
              - IPv4 address of the neighbor.
            type: str
            required: true
          remote_as:
            description:
              - Autonomous system number of the neighbor, as in V(65001), or in the dotted form, as
                in V(1.10). The default value is V(1).
            type: str
          update_source:
            description:
              - Name of the IP interface whose address is the source of the session. AOS chooses the
                interface when it is left out. Give the name and not the address, which AOS replaces
                by the name.
            type: str
          peer_type:
            description:
              - V(fabric) says that the neighbor is in the EVPN fabric. The default value is V(default).
                The EVPN address family must be enabled first, see M(ale.aos8.aos8_bgp_address_family).
            type: str
            choices:
              - fabric
              - default
          route_reflector_client:
            description:
              - Makes the neighbor a client of the route reflector.
            type: bool
          ebgp_multihop:
            description:
              - Highest number of hops to the neighbor, from 1 to 255. Mutually exclusive with O(config.neighbors[].ttl_security).
            type: int
          ttl_security:
            description:
              - Highest number of hops between the switch and the neighbor, from 0 to 255. It must be
                set on both sides of the session.
            type: int
          timers:
            description:
              - Timers of the session. The new values apply when the session restarts, which the module
                does not do.
            type: dict
            suboptions:
              keepalive:
                description:
                  - Time between two keepalive messages, in seconds, from 0 to 21845. The default value
                    is 30.
                type: int
                required: true
              holdtime:
                description:
                  - Time without a message after which the session is closed, in seconds, 0 or from
                    3 to 65535, and at least three times O(config.neighbors[].timers.keepalive). The
                    default value is 90.
                type: int
                required: true
          bfd:
            description:
              - BFD for the neighbor. BFD must also be enabled with O(config.bfd) and on the switch.
            type: bool
          admin_state:
            description:
              - Administrative state of the neighbor. The default value is V(disable).
            type: str
            choices:
              - enable
              - disable
      vrfs:
        description:
          - The configuration of BGP in other VRFs.
        type: list
        elements: dict
        suboptions:
          vrf:
            description:
              - Name of the VRF.
            type: str
            required: true
          router_id:
            description:
              - Router ID, written as an IPv4 address. AOS has one router ID in each VRF, for OSPF and
                BGP.
              - It does not change when it is left out. AOS has no command to remove it, so O(state=deleted)
                keeps it.
            type: str
          as_number:
            description:
              - Autonomous system number of the switch, as in V(65001), or in the dotted form, as in
                V(1.10). The default value of AOS is V(1). With O(state=replaced) and O(state=overridden),
                it does not change when it is left out.
            type: str
          evpn_fabric_as_number:
            description:
              - Autonomous system number of the EVPN fabric.
            type: str
          evpn_interop_vtep_discovery:
            description:
              - Finds the tunnel endpoints of the other switches from their MAC/IP and IP prefix routes,
                for an EVPN fabric with switches of other vendors.
              - It is supported with AOS 8.11.69.R02.
            type: bool
          client_to_client_reflection:
            description:
              - Makes the switch a route reflector.
            type: bool
          cluster_id:
            description:
              - Cluster ID of the route reflector, written as an IPv4 address.
            type: str
          bfd:
            description:
              - BFD for BGP. It must also be enabled on the switch.
            type: bool
          admin_state:
            description:
              - Administrative state of BGP. The default value is V(disable).
            type: str
            choices:
              - enable
              - disable
          neighbors:
            description:
              - The BGP neighbors.
            type: list
            elements: dict
            suboptions:
              neighbor_address:
                description:
                  - IPv4 address of the neighbor.
                type: str
                required: true
              remote_as:
                description:
                  - Autonomous system number of the neighbor, as in V(65001), or in the dotted form,
                    as in V(1.10). The default value is V(1).
                type: str
              update_source:
                description:
                  - Name of the IP interface whose address is the source of the session. AOS chooses
                    the interface when it is left out. Give the name and not the address, which AOS
                    replaces by the name.
                type: str
              peer_type:
                description:
                  - V(fabric) says that the neighbor is in the EVPN fabric. The default value is V(default).
                    The EVPN address family must be enabled first, see M(ale.aos8.aos8_bgp_address_family).
                type: str
                choices:
                  - fabric
                  - default
              route_reflector_client:
                description:
                  - Makes the neighbor a client of the route reflector.
                type: bool
              ebgp_multihop:
                description:
                  - Highest number of hops to the neighbor, from 1 to 255. Mutually exclusive with O(config.vrfs[].neighbors[].ttl_security).
                type: int
              ttl_security:
                description:
                  - Highest number of hops between the switch and the neighbor, from 0 to 255. It must
                    be set on both sides of the session.
                type: int
              timers:
                description:
                  - Timers of the session. The new values apply when the session restarts, which the
                    module does not do.
                type: dict
                suboptions:
                  keepalive:
                    description:
                      - Time between two keepalive messages, in seconds, from 0 to 21845. The default
                        value is 30.
                    type: int
                    required: true
                  holdtime:
                    description:
                      - Time without a message after which the session is closed, in seconds, 0 or from
                        3 to 65535, and at least three times O(config.vrfs[].neighbors[].timers.keepalive).
                        The default value is 90.
                    type: int
                    required: true
              bfd:
                description:
                  - BFD for the neighbor. BFD must also be enabled with O(config.vrfs[].bfd) and on
                    the switch.
                type: bool
              admin_state:
                description:
                  - Administrative state of the neighbor. The default value is V(disable).
                type: str
                choices:
                  - enable
                  - disable
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot bgp) from the switch, and of C(show configuration
        snapshot ip-routing) for O(config.router_id).
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) makes BGP match the task exactly, in the VRFs of the task. Options that are left
        out go back to their default value, and neighbors that are not in the task are removed.
      - C(overridden) does the same, and removes the configuration of BGP from the VRFs that are not
        in the task.
      - C(deleted) disables BGP, removes the neighbors, and puts every option back to its default value,
        in every VRF. With O(config), only the given neighbors are removed, and the whole configuration
        of a VRF of O(config.vrfs) that is given alone.
      - C(gathered) reads the configuration of every VRF from the switch and returns it as RV(gathered).
        Nothing is changed.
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
- name: Configure BGP and its neighbors
  ale.aos8.aos8_bgp_global:
    config:
      as_number: '65001'
      admin_state: enable
      neighbors:
        - neighbor_address: 10.10.10.21
          remote_as: '65021'
          update_source: Loopback0
          ebgp_multihop: 5
          bfd: true
          admin_state: enable
        - neighbor_address: 10.10.10.22
          remote_as: '65001'
          ttl_security: 2
          peer_type: fabric
    state: merged

# Commands sent to the switch
# ---------------------------
# ip bgp autonomous-system 65001
# ip bgp neighbor 10.10.10.21
# ip bgp neighbor 10.10.10.21 remote-as 65021
# ip bgp neighbor 10.10.10.21 update-source "Loopback0"
# ip bgp neighbor 10.10.10.21 ebgp-multihop 5
# ip bgp neighbor 10.10.10.21 bfd-state enable
# ip bgp neighbor 10.10.10.21 admin-state enable
# ip bgp neighbor 10.10.10.22
# ip bgp neighbor 10.10.10.22 remote-as 65001
# ip bgp neighbor 10.10.10.22 evpn-nbr-type-fabric
# ip bgp neighbor 10.10.10.22 ttl-security 2
# ip bgp admin-state enable

- name: Change one neighbor and add another one
  ale.aos8.aos8_bgp_global:
    config:
      neighbors:
        - neighbor_address: 10.10.10.21
          ebgp_multihop: 6
          timers:
            keepalive: 3
            holdtime: 9
        - neighbor_address: 10.10.10.23
          remote_as: '1.10'
          peer_type: default
          admin_state: disable
    state: merged

# Commands sent to the switch
# ---------------------------
# ip bgp neighbor 10.10.10.21 ebgp-multihop 6
# ip bgp neighbor 10.10.10.21 timers 3 9
# ip bgp neighbor 10.10.10.23
# ip bgp neighbor 10.10.10.23 remote-as 65546

- name: Make the switch a route reflector (BGP is disabled for the change)
  ale.aos8.aos8_bgp_global:
    config:
      admin_state: disable
      client_to_client_reflection: true
      cluster_id: 1.1.1.1
      evpn_fabric_as_number: '1000'
      bfd: true
      neighbors:
        - neighbor_address: 10.10.10.22
          route_reflector_client: true
    state: merged

# Commands sent to the switch
# ---------------------------
# ip bgp admin-state disable
# ip bgp evpn-fabric-autonomous-system 1000
# ip bgp client-to-client reflection
# ip bgp cluster-id 1.1.1.1
# ip bgp bfd-state enable
# ip bgp neighbor 10.10.10.22 route-reflector-client

- name: Find the tunnel endpoints of switches of other vendors
  ale.aos8.aos8_bgp_global:
    config:
      evpn_interop_vtep_discovery: true
    state: merged

# Commands sent to the switch
# ---------------------------
# ip bgp evpn interop remote-vtep-discovery mac-ip-prefix-routes enable

- name: Configure BGP in a VRF
  ale.aos8.aos8_bgp_global:
    config:
      vrfs:
        - vrf: RED
          as_number: '65099'
          admin_state: enable
          neighbors:
            - neighbor_address: 10.33.0.2
              remote_as: '65098'
              admin_state: enable
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED ip load bgp
# vrf RED ip bgp autonomous-system 65099
# vrf RED ip bgp neighbor 10.33.0.2
# vrf RED ip bgp neighbor 10.33.0.2 remote-as 65098
# vrf RED ip bgp neighbor 10.33.0.2 admin-state enable
# vrf RED ip bgp admin-state enable

- name: Read the configuration of BGP from the switch
  ale.aos8.aos8_bgp_global:
    state: gathered

- name: Set the router ID of a VRF
  ale.aos8.aos8_bgp_global:
    config:
      vrfs:
        - vrf: RED
          router_id: 10.33.0.1
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED ip router router-id 10.33.0.1

- name: Make BGP match the task exactly in the default VRF
  ale.aos8.aos8_bgp_global:
    config:
      as_number: '65001'
      neighbors:
        - neighbor_address: 10.10.10.21
          remote_as: '65021'
          bfd: false
          admin_state: enable
    state: replaced

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no ip bgp neighbor 10.10.10.22
# no ip bgp neighbor 10.10.10.23
# ip bgp cluster-id 0.0.0.0
# no ip bgp client-to-client reflection
# no ip bgp evpn-fabric-autonomous-system
# ip bgp bfd-state disable
# no ip bgp neighbor 10.10.10.21 ebgp-multihop
# ip bgp neighbor 10.10.10.21 update-source
# ip bgp neighbor 10.10.10.21 timers 30 90
# ip bgp neighbor 10.10.10.21 bfd-state disable

- name: Keep only this configuration of BGP, in every VRF
  ale.aos8.aos8_bgp_global:
    config:
      as_number: '65002'
      client_to_client_reflection: false
      neighbors:
        - neighbor_address: 10.10.10.21
          remote_as: '65021'
          admin_state: enable
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# ip bgp autonomous-system 65002
# vrf RED no ip bgp neighbor 10.33.0.2
# vrf RED ip bgp admin-state disable
# vrf RED ip bgp autonomous-system 1

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_bgp_global:
    config:
      as_number: '65010'
      neighbors:
        - neighbor_address: 1.1.1.1
          remote_as: '65010'
          route_reflector_client: false
      vrfs:
        - vrf: BLUE
          evpn_fabric_as_number: '9'
          evpn_interop_vtep_discovery: true
          client_to_client_reflection: true
          cluster_id: 9.9.9.9
          bfd: true
          admin_state: disable
          neighbors:
            - neighbor_address: 2.2.2.2
              peer_type: fabric
              update_source: lo
              route_reflector_client: true
              ttl_security: 1
              bfd: true
              admin_state: disable
            - neighbor_address: 3.3.3.3
              ebgp_multihop: 2
              peer_type: default
    state: rendered

# Value returned as rendered
# --------------------------
# - ip load bgp
# - vrf BLUE ip load bgp
# - ip bgp autonomous-system 65010
# - vrf BLUE ip bgp evpn-fabric-autonomous-system 9
# - vrf BLUE ip bgp evpn interop remote-vtep-discovery mac-ip-prefix-routes enable
# - vrf BLUE ip bgp client-to-client reflection
# - vrf BLUE ip bgp cluster-id 9.9.9.9
# - vrf BLUE ip bgp bfd-state enable
# - ip bgp neighbor 1.1.1.1
# - ip bgp neighbor 1.1.1.1 remote-as 65010
# - vrf BLUE ip bgp neighbor 2.2.2.2
# - vrf BLUE ip bgp neighbor 2.2.2.2 update-source "lo"
# - vrf BLUE ip bgp neighbor 2.2.2.2 evpn-nbr-type-fabric
# - vrf BLUE ip bgp neighbor 2.2.2.2 route-reflector-client
# - vrf BLUE ip bgp neighbor 2.2.2.2 ttl-security 1
# - vrf BLUE ip bgp neighbor 2.2.2.2 bfd-state enable
# - vrf BLUE ip bgp neighbor 3.3.3.3
# - vrf BLUE ip bgp neighbor 3.3.3.3 ebgp-multihop 2

- name: Convert configuration lines into structured data
  ale.aos8.aos8_bgp_global:
    running_config: |
      ip load bgp
      ip bgp autonomous-system 65001
      ip bgp neighbor 1.1.1.10
      ip bgp neighbor 1.1.1.10 remote-as 65001
      ip bgp neighbor 1.1.1.10 admin-state enable
      ip bgp admin-state enable
    state: parsed

# Value returned as parsed
# ------------------------
# as_number: '65001'
# admin_state: enable
# neighbors:
#   - neighbor_address: 1.1.1.10
#     remote_as: '65001'
#     admin_state: enable

- name: Remove a neighbor
  ale.aos8.aos8_bgp_global:
    config:
      neighbors:
        - neighbor_address: 10.10.10.21
    state: deleted

# Commands sent to the switch
# ---------------------------
# no ip bgp neighbor 10.10.10.21

- name: Remove the configuration of BGP from one VRF (the default VRF does not change)
  ale.aos8.aos8_bgp_global:
    config:
      vrfs:
        - vrf: RED
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf RED ip bgp autonomous-system 1

- name: Remove the whole configuration of BGP
  ale.aos8.aos8_bgp_global:
    state: deleted

# Commands sent to the switch
# ---------------------------
# ip bgp admin-state disable
# no ip bgp neighbor 10.10.10.22
# ip bgp autonomous-system 1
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
    - ip bgp autonomous-system 65001
    - ip bgp neighbor 10.10.10.21
    - ip bgp neighbor 10.10.10.21 remote-as 65021
    - ip bgp neighbor 10.10.10.21 update-source "Loopback0"
    - ip bgp neighbor 10.10.10.21 ebgp-multihop 5
    - ip bgp neighbor 10.10.10.21 bfd-state enable
    - ip bgp neighbor 10.10.10.21 admin-state enable
    - ip bgp neighbor 10.10.10.22
    - ip bgp neighbor 10.10.10.22 remote-as 65001
    - ip bgp neighbor 10.10.10.22 evpn-nbr-type-fabric
    - ip bgp neighbor 10.10.10.22 ttl-security 2
    - ip bgp admin-state enable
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
    as_number: '65001'
    admin_state: enable
    neighbors:
      - neighbor_address: 1.1.1.10
        remote_as: '65001'
        admin_state: enable
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - ip load bgp
    - vrf BLUE ip load bgp
    - ip bgp autonomous-system 65010
    - vrf BLUE ip bgp evpn-fabric-autonomous-system 9
    - vrf BLUE ip bgp evpn interop remote-vtep-discovery mac-ip-prefix-routes enable
    - vrf BLUE ip bgp client-to-client reflection
    - vrf BLUE ip bgp cluster-id 9.9.9.9
    - vrf BLUE ip bgp bfd-state enable
    - ip bgp neighbor 1.1.1.1
    - ip bgp neighbor 1.1.1.1 remote-as 65010
    - vrf BLUE ip bgp neighbor 2.2.2.2
    - vrf BLUE ip bgp neighbor 2.2.2.2 update-source "lo"
    - vrf BLUE ip bgp neighbor 2.2.2.2 evpn-nbr-type-fabric
    - vrf BLUE ip bgp neighbor 2.2.2.2 route-reflector-client
    - vrf BLUE ip bgp neighbor 2.2.2.2 ttl-security 1
    - vrf BLUE ip bgp neighbor 2.2.2.2 bfd-state enable
    - vrf BLUE ip bgp neighbor 3.3.3.3
    - vrf BLUE ip bgp neighbor 3.3.3.3 ebgp-multihop 2
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.bgp_global.bgp_global import (
    BgpGlobalArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.bgp_global.bgp_global import (
    BgpGlobal,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=BgpGlobalArgs.argument_spec,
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

    result = BgpGlobal(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
