#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_ip_router_router_id
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_ip_router_router_id
short_description: Resource module to configure the router ID
description:
  - This module sets the router ID of the default VRF on Alcatel-Lucent Enterprise OmniSwitch devices
    running AOS 8.
version_added: 1.2.0
author:
  - Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - Without a router ID in its configuration, the switch uses its primary address, which C(show ip router-id)
    gives. AOS has no command to remove the router ID, so C(deleted) sets it to this address.
options:
  config:
    description:
      - The router ID.
    type: dict
    suboptions:
      router_id:
        description:
          - Router ID, written as an IPv4 address. It is needed, except with O(state=deleted).
        type: str
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot ip-routing) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) does the same as C(merged).
      - C(overridden) does the same as C(merged).
      - C(deleted) sets the router ID back to the primary address of the switch. O(config) is not needed.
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
- name: Set the router ID
  ale.aos8.aos8_ip_router_router_id:
    config:
      router_id: 10.255.1.1
    state: merged

# Commands sent to the switch
# ---------------------------
# ip router router-id 10.255.1.1

- name: Replace the router ID
  ale.aos8.aos8_ip_router_router_id:
    config:
      router_id: 10.255.1.2
    state: replaced

# Commands sent to the switch
# ---------------------------
# ip router router-id 10.255.1.2

- name: Read the router ID from the switch
  ale.aos8.aos8_ip_router_router_id:
    state: gathered

- name: Override the router ID
  ale.aos8.aos8_ip_router_router_id:
    config:
      router_id: 10.255.1.4
    state: overridden

# Commands sent to the switch
# ---------------------------
# ip router router-id 10.255.1.4

- name: Put the router ID back to the address that the switch uses by default
  ale.aos8.aos8_ip_router_router_id:
    state: deleted

# Commands sent to the switch
# ---------------------------
# ip router router-id 10.255.9.9

- name: Show the command for a router ID without connecting to the switch
  ale.aos8.aos8_ip_router_router_id:
    config:
      router_id: 1.1.1.1
    state: rendered

# Value returned as rendered
# --------------------------
# - ip router router-id 1.1.1.1

- name: Convert configuration lines into structured data
  ale.aos8.aos8_ip_router_router_id:
    running_config: |
      ip router router-id 1.1.1.10
      vrf RED ip router router-id 2.2.2.10
    state: parsed

# Value returned as parsed
# ------------------------
# router_id: 1.1.1.10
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
    - ip router router-id 10.255.1.1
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
    router_id: 1.1.1.10
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - ip router router-id 1.1.1.1
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_router_router_id.ip_router_router_id import (
    IpRouterRouterIdArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.ip_router_router_id.ip_router_router_id import (
    IpRouterRouterId,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IpRouterRouterIdArgs.argument_spec,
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

    result = IpRouterRouterId(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
