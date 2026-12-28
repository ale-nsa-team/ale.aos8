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
  - This module enables the address families of BGP, and activates them for the neighbors, on Alcatel-Lucent
    Enterprise OmniSwitch devices running AOS 8. It manages the EVPN address family.
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The neighbors must exist. M(ale.aos8.aos8_bgp_global) creates them.
  - AOS enables or disables an address family only while BGP is disabled. The module does not do it,
    because it stops every BGP session. For a new configuration, create the neighbors first, then the
    address family, and give O(ale.aos8.aos8_bgp_global#module:config.admin_state=enable) in a last
    task.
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
              - Address family.
            type: str
            required: true
            choices:
              - l2vpn
          safi:
            description:
              - Subsequent address family.
            type: str
            choices:
              - evpn
            default: evpn
          vrf:
            description:
              - Name of the VRF. The default VRF is used when it is left out.
            type: str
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
                  - Activates the address family for the neighbor. A neighbor that is given without
                    this option is activated.
                type: bool
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot bgp) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) makes each given address family match the task exactly. It is no longer active for
        the neighbors that are not in the task.
      - C(overridden) does the same, and removes the address families that are not in the task, in every
        VRF.
      - C(deleted) removes the given address families, and deactivates them for every neighbor. Without
        O(config), this is done for every address family.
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
    - ip bgp address-family evpn
    - ip bgp neighbor 10.10.10.21 activate-evpn
    - ip bgp neighbor 10.10.10.22 activate-evpn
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
