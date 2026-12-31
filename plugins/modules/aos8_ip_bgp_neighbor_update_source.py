#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_ip_bgp_neighbor_update_source
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_ip_bgp_neighbor_update_source
short_description: Resource module to configure the update source of BGP neighbors
description:
  - This module manages the update source of BGP neighbors, in the default VRF, on Alcatel-Lucent Enterprise
    OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - Ansible AOS8 Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - This module manages one setting. In new playbooks, prefer M(ale.aos8.aos8_bgp_global), which manages
    the whole configuration.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The BGP neighbor must exist. M(ale.aos8.aos8_ip_bgp_neighbor) creates it. The module checks it first
    and sends nothing when a neighbor is missing.
  - The session with the neighbor is restarted.
options:
  config:
    description:
      - A list of BGP neighbors.
    type: list
    elements: dict
    suboptions:
      ip_address:
        description:
          - IPv4 address of the neighbor.
        type: str
        required: true
      interface_name:
        description:
          - Name of the IP interface whose address is the source of the session. AOS chooses the interface
            when it is left out.
          - 'Give the name and not the address: AOS replaces an address by the name of its interface,
            and the module would then find a difference at each run.'
        type: str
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
      - C(replaced) makes each given neighbor match the task.
      - C(overridden) makes the whole resource match the task. The neighbors that are not in the task
        lose this setting.
      - C(deleted) removes this setting from the given neighbors. Without O(config), this is done for
        every neighbor.
      - C(gathered) reads the configuration of the default VRF from the switch and returns it as RV(gathered).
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
- name: Set the update source of two neighbors
  ale.aos8.aos8_ip_bgp_neighbor_update_source:
    config:
      - ip_address: 10.10.10.21
        interface_name: Loopback0
      - ip_address: 10.10.10.22
        interface_name: Loopback0
    state: merged

# Commands sent to the switch
# ---------------------------
# ip bgp neighbor 10.10.10.21 update-source "Loopback0"
# ip bgp neighbor 10.10.10.22 update-source "Loopback0"

- name: Give a neighbor already set and another one in the same list
  ale.aos8.aos8_ip_bgp_neighbor_update_source:
    config:
      - ip_address: 10.10.10.21
        interface_name: Loopback0
      - ip_address: 10.10.10.23
        interface_name: int_10
    state: merged

# Commands sent to the switch
# ---------------------------
# ip bgp neighbor 10.10.10.23 update-source "int_10"

- name: Change the update source, replaced state
  ale.aos8.aos8_ip_bgp_neighbor_update_source:
    config:
      - ip_address: 10.10.10.21
        interface_name: int_10
    state: replaced

# Commands sent to the switch
# ---------------------------
# ip bgp neighbor 10.10.10.21 update-source "int_10"

- name: Let AOS choose the interface again
  ale.aos8.aos8_ip_bgp_neighbor_update_source:
    config:
      - ip_address: 10.10.10.21
    state: replaced

# Commands sent to the switch
# ---------------------------
# ip bgp neighbor 10.10.10.21 update-source

- name: Read the update source from the switch
  ale.aos8.aos8_ip_bgp_neighbor_update_source:
    state: gathered

- name: Keep it for one neighbor only
  ale.aos8.aos8_ip_bgp_neighbor_update_source:
    config:
      - ip_address: 10.10.10.23
        interface_name: int_10
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# ip bgp neighbor 10.10.10.21 update-source

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_ip_bgp_neighbor_update_source:
    config:
      - ip_address: 192.0.2.1
        interface_name: Loopback0
    state: rendered

# Value returned as rendered
# --------------------------
# - ip bgp neighbor 192.0.2.1 update-source "Loopback0"

- name: Convert configuration lines into structured data
  ale.aos8.aos8_ip_bgp_neighbor_update_source:
    running_config: |
      ip bgp neighbor 192.0.2.1
      ip bgp neighbor 192.0.2.1 update-source "Loopback0"
      vrf RED ip bgp neighbor 192.0.2.9 update-source "Loopback0"
    state: parsed

# Value returned as parsed
# ------------------------
# - ip_address: 192.0.2.1
#   interface_name: Loopback0

- name: Remove it from one neighbor
  ale.aos8.aos8_ip_bgp_neighbor_update_source:
    config:
      - ip_address: 10.10.10.23
    state: deleted

# Commands sent to the switch
# ---------------------------
# ip bgp neighbor 10.10.10.23 update-source

- name: Remove it from every neighbor
  ale.aos8.aos8_ip_bgp_neighbor_update_source:
    state: deleted

# Commands sent to the switch
# ---------------------------
# ip bgp neighbor 10.10.10.21 update-source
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
    - ip bgp neighbor 10.10.10.21 update-source "Loopback0"
    - ip bgp neighbor 10.10.10.22 update-source "Loopback0"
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
    - ip_address: 192.0.2.1
      interface_name: Loopback0
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - ip bgp neighbor 192.0.2.1 update-source "Loopback0"
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_bgp_neighbor_update_source.ip_bgp_neighbor_update_source import (
    IpBgpNeighborUpdateSourceArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.ip_bgp_neighbor_update_source.ip_bgp_neighbor_update_source import (
    IpBgpNeighborUpdateSource,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IpBgpNeighborUpdateSourceArgs.argument_spec,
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

    result = IpBgpNeighborUpdateSource(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
