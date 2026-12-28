#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_ip_interface_anycast_gateway_address
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_ip_interface_anycast_gateway_address
short_description: Resource module to configure the anycast gateway address of IP interfaces
description:
  - This module manages the anycast gateway address of the IP interfaces that are bound to a service,
    on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - In new playbooks, prefer M(ale.aos8.aos8_l3_interfaces), which has the options of several modules
    in one.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The interface must exist. M(ale.aos8.aos8_ip_interface) creates it.
  - The VRF needs a MAC address for its anycast gateways. M(ale.aos8.aos8_ip_anycast_gateway_mac) sets
    it.
options:
  config:
    description:
      - A list of IP interfaces.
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
      if_name:
        description:
          - Name of the IP interface. It is case sensitive and can contain spaces.
        type: str
        required: true
      anycast_gateway_address:
        description:
          - The anycast gateway address. It is needed, except with O(state=deleted).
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
      - C(overridden) makes the whole resource match the task. The address is removed from the interfaces
        that are not in the task, in every VRF.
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
- name: Set the anycast gateway address of two IP interfaces
  ale.aos8.aos8_ip_interface_anycast_gateway_address:
    config:
      - if_name: irb1300
        anycast_gateway_address: 10.130.0.254
        vrf_name: RED
      - if_name: irb1301
        anycast_gateway_address: 10.131.0.254
        vrf_name: RED
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED ip interface "irb1300" anycast-gateway-address 10.130.0.254
# vrf RED ip interface "irb1301" anycast-gateway-address 10.131.0.254

- name: Change one address and keep the other one
  ale.aos8.aos8_ip_interface_anycast_gateway_address:
    config:
      - if_name: irb1300
        anycast_gateway_address: 10.130.0.254
        vrf_name: RED
      - if_name: irb1301
        anycast_gateway_address: 10.131.0.253
        vrf_name: RED
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED ip interface "irb1301" anycast-gateway-address 10.131.0.253

- name: Read the anycast gateway addresses from the switch
  ale.aos8.aos8_ip_interface_anycast_gateway_address:
    state: gathered

- name: Change the address of an interface, replaced state
  ale.aos8.aos8_ip_interface_anycast_gateway_address:
    config:
      - if_name: irb1300
        anycast_gateway_address: 10.130.0.253
        vrf_name: RED
    state: replaced

# Commands sent to the switch
# ---------------------------
# vrf RED ip interface "irb1300" anycast-gateway-address 10.130.0.253

- name: Keep the address of one interface only (every other one is removed)
  ale.aos8.aos8_ip_interface_anycast_gateway_address:
    config:
      - if_name: irb1300
        anycast_gateway_address: 10.130.0.253
        vrf_name: RED
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# vrf RED no ip interface "irb1301" anycast-gateway-address

- name: Show the command without connecting to the switch
  ale.aos8.aos8_ip_interface_anycast_gateway_address:
    config:
      - if_name: irb 9
        anycast_gateway_address: 10.9.0.254
        vrf_name: GREEN
    state: rendered

# Value returned as rendered
# --------------------------
# - vrf GREEN ip interface "irb 9" anycast-gateway-address 10.9.0.254

- name: Convert configuration lines into structured data
  ale.aos8.aos8_ip_interface_anycast_gateway_address:
    running_config: |
      vrf RED ip interface "irb100" address 10.100.0.1 mask 255.255.255.0 service 100 anycast-gateway-address 10.100.0.254 ifindex 2
    state: parsed

# Value returned as parsed
# ------------------------
# - if_name: irb100
#   anycast_gateway_address: 10.100.0.254
#   vrf_name: RED

- name: Remove the address of an interface
  ale.aos8.aos8_ip_interface_anycast_gateway_address:
    config:
      - if_name: irb1300
        vrf_name: RED
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf RED no ip interface "irb1300" anycast-gateway-address

- name: Remove every anycast gateway address
  ale.aos8.aos8_ip_interface_anycast_gateway_address:
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf RED no ip interface "irb1302" anycast-gateway-address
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
    - vrf RED ip interface "irb1300" anycast-gateway-address 10.130.0.254
    - vrf RED ip interface "irb1301" anycast-gateway-address 10.131.0.254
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
    - if_name: irb100
      anycast_gateway_address: 10.100.0.254
      vrf_name: RED
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vrf GREEN ip interface "irb 9" anycast-gateway-address 10.9.0.254
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_interface_anycast_gateway_address.ip_interface_anycast_gateway_address import (
    IpInterfaceAnycastGatewayAddressArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.ip_interface_anycast_gateway_address.ip_interface_anycast_gateway_address import (
    IpInterfaceAnycastGatewayAddress,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IpInterfaceAnycastGatewayAddressArgs.argument_spec,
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

    result = IpInterfaceAnycastGatewayAddress(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
