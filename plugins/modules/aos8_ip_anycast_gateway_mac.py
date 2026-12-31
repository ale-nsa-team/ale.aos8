#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_ip_anycast_gateway_mac
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_ip_anycast_gateway_mac
short_description: Resource module to configure the MAC address of the anycast gateways
description:
  - This module manages the MAC address that the anycast gateways of a VRF use, on Alcatel-Lucent Enterprise
    OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The switches of a fabric must use the same address for a VRF.
  - AOS refuses to remove the address while an IP interface of the VRF has an anycast gateway address.
    M(ale.aos8.aos8_ip_interface_anycast_gateway_address) removes them.
options:
  config:
    description:
      - A list of addresses, one for each VRF at most.
    type: list
    elements: dict
    suboptions:
      vrf_name:
        description:
          - Name of the VRF. The default VRF is used when it is left out.
        type: str
      default:
        description:
          - Says that the entry is in the default VRF, which is the case when O(config[].vrf_name) is
            left out.
        type: bool
      mac_type:
        description:
          - V(auto) lets AOS choose the address, and V(manual) uses O(config[].mac_address).
          - When it is left out, it is V(manual) if O(config[].mac_address) is given. One of the two
            is needed, except with O(state=deleted).
        type: str
        choices:
          - auto
          - manual
      mac_address:
        description:
          - The MAC address, when O(config[].mac_type=manual).
        type: str
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot ip) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) does the same as C(merged).
      - C(overridden) makes the whole resource match the task. The address is removed from the VRFs
        that are not in the task.
      - C(deleted) removes the given entries. Without O(config), every entry of this resource is removed.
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
- name: Set the address of the anycast gateways in two VRFs
  ale.aos8.aos8_ip_anycast_gateway_mac:
    config:
      - vrf_name: RED
        mac_type: auto
      - vrf_name: BLUE
        mac_type: manual
        mac_address: 00:00:5e:00:01:02
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED ip anycast-gateway-mac auto
# vrf BLUE ip anycast-gateway-mac 00:00:5e:00:01:02

- name: Give an existing address and a new one in the same list
  ale.aos8.aos8_ip_anycast_gateway_mac:
    config:
      - vrf_name: RED
        mac_type: auto
      - default: true
        mac_type: auto
    state: merged

# Commands sent to the switch
# ---------------------------
# ip anycast-gateway-mac auto

- name: Read the addresses from the switch
  ale.aos8.aos8_ip_anycast_gateway_mac:
    state: gathered

- name: Change the address of a VRF
  ale.aos8.aos8_ip_anycast_gateway_mac:
    config:
      - vrf_name: RED
        mac_type: manual
        mac_address: 00:00:5e:00:01:03
    state: replaced

# Commands sent to the switch
# ---------------------------
# vrf RED ip anycast-gateway-mac 00:00:5e:00:01:03

- name: Keep the address of one VRF only (every other one is removed)
  ale.aos8.aos8_ip_anycast_gateway_mac:
    config:
      - vrf_name: RED
        mac_type: auto
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no ip anycast-gateway-mac
# vrf BLUE no ip anycast-gateway-mac
# vrf RED ip anycast-gateway-mac auto

- name: Show the command without connecting to the switch
  ale.aos8.aos8_ip_anycast_gateway_mac:
    config:
      - vrf_name: GREEN
        mac_type: auto
    state: rendered

# Value returned as rendered
# --------------------------
# - vrf GREEN ip anycast-gateway-mac auto

- name: Convert configuration lines into structured data
  ale.aos8.aos8_ip_anycast_gateway_mac:
    running_config: |
      vrf RED ip anycast-gateway-mac auto
      vrf BLUE ip anycast-gateway-mac 00:00:5e:00:01:02
    state: parsed

# Value returned as parsed
# ------------------------
# - vrf_name: RED
#   mac_type: auto
# - vrf_name: BLUE
#   mac_type: manual
#   mac_address: 00:00:5e:00:01:02

- name: Remove the address of a VRF
  ale.aos8.aos8_ip_anycast_gateway_mac:
    config:
      - vrf_name: RED
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf RED no ip anycast-gateway-mac

- name: Remove every address
  ale.aos8.aos8_ip_anycast_gateway_mac:
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf BLUE no ip anycast-gateway-mac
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
    - vrf RED ip anycast-gateway-mac auto
    - vrf BLUE ip anycast-gateway-mac 00:00:5e:00:01:02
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
    - vrf_name: RED
      mac_type: auto
    - vrf_name: BLUE
      mac_type: manual
      mac_address: 00:00:5e:00:01:02
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vrf GREEN ip anycast-gateway-mac auto
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_anycast_gateway_mac.ip_anycast_gateway_mac import (
    IpAnycastGatewayMacArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.ip_anycast_gateway_mac.ip_anycast_gateway_mac import (
    IpAnycastGatewayMac,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IpAnycastGatewayMacArgs.argument_spec,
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

    result = IpAnycastGatewayMac(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
