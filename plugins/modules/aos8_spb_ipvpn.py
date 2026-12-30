#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_spb_ipvpn
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_spb_ipvpn
short_description: Resource module to configure the L3 VPNs of SPB
description:
  - This module binds VRFs to SPB services, and redistributes routes between them, on Alcatel-Lucent
    Enterprise OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The VRF must exist. M(ale.aos8.aos8_vrf) creates it. AOS removes its binds with it.
  - A bind is active when the I-SID has a service on the switch, with an IP interface that has the address
    of the gateway in the VRF. Create them first with M(ale.aos8.aos8_service_spb) and M(ale.aos8.aos8_l3_interfaces).
    C(show spb ipvpn bind) shows C(*) in front of an active bind.
  - The VRF also needs an export, to send its routes, and an import from the I-SID, to receive the routes
    of the other switches. M(ale.aos8.aos8_vrf_address_family) manages them.
  - AOS cannot change a bind or a redistribution. The module removes it and creates it again, which
    interrupts the traffic of the VPN.
  - The route maps must exist in the default VRF. M(ale.aos8.aos8_route_maps) creates them.
options:
  config:
    description:
      - A list of I-SIDs.
    type: list
    elements: dict
    suboptions:
      isid:
        description:
          - The I-SID of the L3 VPN, from 256 to 16777214.
        type: int
        required: true
      address_families:
        description:
          - The address families of the L3 VPN.
        type: list
        elements: dict
        suboptions:
          afi:
            description:
              - Address family.
            type: str
            choices:
              - ipv4
            default: ipv4
          binds:
            description:
              - The VRFs that exchange their routes with the I-SID.
            type: list
            elements: dict
            suboptions:
              vrf:
                description:
                  - Name of the VRF. V(default) is the default VRF.
                type: str
                required: true
              gateway:
                description:
                  - Address of the switch in the network of the I-SID. The other switches send the traffic
                    of the VPN to it.
                type: str
                required: true
              route_map:
                description:
                  - Name of the route map that filters the routes, without a space. Every route is taken
                    when it is left out.
                type: str
          redistribute:
            description:
              - The other sources whose routes are sent to the I-SID. Each entry has either O(config[].address_families[].redistribute[].vrf)
                or O(config[].address_families[].redistribute[].isid).
              - AOS refuses a VRF that is bound to the same I-SID.
            type: list
            elements: dict
            suboptions:
              vrf:
                description:
                  - Name of the source VRF. V(default) is the default VRF.
                type: str
              isid:
                description:
                  - The source I-SID.
                type: int
              route_map:
                description:
                  - Name of the route map that filters the routes, without a space. Every route is taken
                    when it is left out.
                type: str
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot spb-isis) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) makes each given I-SID match the task exactly. Its other binds and redistributions
        are removed.
      - C(overridden) does the same, and removes the binds and the redistributions of the I-SIDs that
        are not in the task.
      - C(deleted) removes the binds and the redistributions of the given I-SIDs. Without O(config),
        this is done for every I-SID.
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
- name: Bind a VRF to its I-SID
  ale.aos8.aos8_spb_ipvpn:
    config:
      - isid: 11500
        address_families:
          - afi: ipv4
            binds:
              - vrf: RED
                gateway: 198.51.100.1
    state: merged

# Commands sent to the switch
# ---------------------------
# spb ipvpn bind vrf RED isid 11500 gateway 198.51.100.1 all-routes

- name: Add another L3 VPN that also sends the routes of other sources
  ale.aos8.aos8_spb_ipvpn:
    config:
      - isid: 11501
        address_families:
          - afi: ipv4
            binds:
              - vrf: BLUE
                gateway: 203.0.113.1
                route_map: R1
            redistribute:
              - vrf: RED
              - isid: 11500
                route_map: R1
    state: merged

# Commands sent to the switch
# ---------------------------
# spb ipvpn bind vrf BLUE isid 11501 gateway 203.0.113.1 import-route-map R1
# spb ipvpn redist source-vrf RED destination-isid 11501 all-routes
# spb ipvpn redist source-isid 11500 destination-isid 11501 route-map R1

- name: Filter the routes of a bind (it is created again)
  ale.aos8.aos8_spb_ipvpn:
    config:
      - isid: 11500
        address_families:
          - afi: ipv4
            binds:
              - vrf: RED
                gateway: 198.51.100.1
                route_map: R1
    state: merged

# Commands sent to the switch
# ---------------------------
# no spb ipvpn bind vrf RED isid 11500 gateway 198.51.100.1
# spb ipvpn bind vrf RED isid 11500 gateway 198.51.100.1 import-route-map R1

- name: Read the configuration from the switch
  ale.aos8.aos8_spb_ipvpn:
    state: gathered

- name: Make an I-SID match the task exactly
  ale.aos8.aos8_spb_ipvpn:
    config:
      - isid: 11501
        address_families:
          - afi: ipv4
            binds:
              - vrf: BLUE
                gateway: 203.0.113.1
            redistribute:
              - isid: 11500
                route_map: R1
    state: replaced

# Commands sent to the switch
# ---------------------------
# no spb ipvpn redist source-vrf RED destination-isid 11501
# no spb ipvpn bind vrf BLUE isid 11501 gateway 203.0.113.1
# spb ipvpn bind vrf BLUE isid 11501 gateway 203.0.113.1 all-routes

- name: Keep only this L3 VPN
  ale.aos8.aos8_spb_ipvpn:
    config:
      - isid: 11501
        address_families:
          - afi: ipv4
            binds:
              - vrf: RED
                gateway: 198.51.100.1
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no spb ipvpn bind vrf RED isid 11500 gateway 198.51.100.1
# spb ipvpn bind vrf RED isid 11501 gateway 198.51.100.1 all-routes

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_spb_ipvpn:
    config:
      - isid: 10500
        address_families:
          - afi: ipv4
            binds:
              - vrf: USERS
                gateway: 198.51.100.1
            redistribute:
              - vrf: GUESTS
    state: rendered

# Value returned as rendered
# --------------------------
# - spb ipvpn bind vrf USERS isid 10500 gateway 198.51.100.1 all-routes
# - spb ipvpn redist source-vrf GUESTS destination-isid 10500 all-routes

- name: Convert configuration lines into structured data
  ale.aos8.aos8_spb_ipvpn:
    running_config: |
      spb ipvpn bind vrf USERS isid 10500 gateway 198.51.100.1 import-route-map RM1
      spb ipvpn redist source-isid 10501 destination-isid 10500 all-routes
    state: parsed

# Value returned as parsed
# ------------------------
# - isid: 10500
#   address_families:
#     - afi: ipv4
#       binds:
#         - vrf: USERS
#           gateway: 198.51.100.1
#           route_map: RM1
#       redistribute:
#         - isid: 10501

- name: Remove an L3 VPN
  ale.aos8.aos8_spb_ipvpn:
    config:
      - isid: 11501
    state: deleted

# Commands sent to the switch
# ---------------------------
# no spb ipvpn bind vrf RED isid 11501 gateway 198.51.100.1

- name: Remove every L3 VPN
  ale.aos8.aos8_spb_ipvpn:
    state: deleted

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no spb ipvpn bind vrf RED isid 11500 gateway 198.51.100.1
# no spb ipvpn redist source-vrf BLUE destination-isid 11500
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
    - spb ipvpn bind vrf RED isid 11500 gateway 198.51.100.1 all-routes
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
    - isid: 10500
      address_families:
        - afi: ipv4
          binds:
            - vrf: USERS
              gateway: 198.51.100.1
              route_map: RM1
          redistribute:
            - isid: 10501
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - spb ipvpn bind vrf USERS isid 10500 gateway 198.51.100.1 all-routes
    - spb ipvpn redist source-vrf GUESTS destination-isid 10500 all-routes
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.spb_ipvpn.spb_ipvpn import (
    SpbIpvpnArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.spb_ipvpn.spb_ipvpn import (
    SpbIpvpn,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=SpbIpvpnArgs.argument_spec,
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

    result = SpbIpvpn(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
