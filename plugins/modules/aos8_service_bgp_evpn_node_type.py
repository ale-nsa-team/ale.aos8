#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_service_bgp_evpn_node_type
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_service_bgp_evpn_node_type
short_description: Resource module to configure the role of a switch in an EVPN fabric
description:
  - This module sets the role of an Alcatel-Lucent Enterprise OmniSwitch running AOS 8 in an EVPN fabric.
    AOS uses it for the rules of the external BGP sessions.
version_added: 1.2.0
author:
  - ALE AOS8 Collection (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - In new playbooks, prefer M(ale.aos8.aos8_evpn_global), which has the options of several modules
    in one.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - AOS removes this setting from its configuration when it is V(leaf), the default value, so C(deleted)
    sets V(leaf).
options:
  config:
    description:
      - The role of the switch.
    type: dict
    suboptions:
      node_type:
        description:
          - The role. The default value is V(leaf).
          - It is needed, except with O(state=deleted).
        type: str
        choices:
          - leaf
          - border-leaf
          - spine
          - border-spine
          - super-spine
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot svcmgr) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) does the same as C(merged).
      - C(overridden) does the same as C(merged).
      - C(deleted) puts the role back to V(leaf). O(config) is not needed.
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
- name: Make the switch a spine
  ale.aos8.aos8_service_bgp_evpn_node_type:
    config:
      node_type: spine
    state: merged

# Commands sent to the switch
# ---------------------------
# service bgp-evpn node-type spine

- name: Read the role of the switch
  ale.aos8.aos8_service_bgp_evpn_node_type:
    state: gathered

- name: Make the switch a border leaf, replaced state
  ale.aos8.aos8_service_bgp_evpn_node_type:
    config:
      node_type: border-leaf
    state: replaced

# Commands sent to the switch
# ---------------------------
# service bgp-evpn node-type border-leaf

- name: Make the switch a super spine, overridden state
  ale.aos8.aos8_service_bgp_evpn_node_type:
    config:
      node_type: super-spine
    state: overridden

# Commands sent to the switch
# ---------------------------
# service bgp-evpn node-type super-spine

- name: Show the command without connecting to the switch
  ale.aos8.aos8_service_bgp_evpn_node_type:
    config:
      node_type: border-spine
    state: rendered

# Value returned as rendered
# --------------------------
# - service bgp-evpn node-type border-spine

- name: Convert a configuration line into structured data
  ale.aos8.aos8_service_bgp_evpn_node_type:
    running_config: "service bgp-evpn node-type border-spine \n"
    state: parsed

# Value returned as parsed
# ------------------------
# node_type: border-spine

- name: Put the role back to its default value
  ale.aos8.aos8_service_bgp_evpn_node_type:
    state: deleted

# Commands sent to the switch
# ---------------------------
# service bgp-evpn node-type leaf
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
    - service bgp-evpn node-type spine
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
    node_type: border-spine
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - service bgp-evpn node-type border-spine
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_bgp_evpn_node_type.service_bgp_evpn_node_type import (
    ServiceBgpEvpnNodeTypeArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service_bgp_evpn_node_type.service_bgp_evpn_node_type import (
    ServiceBgpEvpnNodeType,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=ServiceBgpEvpnNodeTypeArgs.argument_spec,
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

    result = ServiceBgpEvpnNodeType(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
