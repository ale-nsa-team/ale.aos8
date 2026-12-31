#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_evpn_global
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_evpn_global
short_description: Resource module to configure the place of a switch in an EVPN fabric
description:
  - This module sets the role of an Alcatel-Lucent Enterprise OmniSwitch running AOS 8 in an EVPN fabric,
    and its site and pod identifiers.
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - AOS cannot change the site and pod identifiers. The module removes them and sets the new ones.
  - The site and pod identifiers are for the border leaves and the border spines.
options:
  config:
    description:
      - The place of the switch in the fabric.
    type: dict
    suboptions:
      node_type:
        description:
          - Role of the switch. The default value is V(leaf).
        type: str
        choices:
          - leaf
          - border-leaf
          - spine
          - border-spine
          - super-spine
      site_id:
        description:
          - Site identifier, two bytes separated by a dot, for example V(1.1). It goes with O(config.pod_id).
        type: str
      pod_id:
        description:
          - Pod identifier, from 1 to 255. It goes with O(config.site_id).
        type: int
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
      - C(replaced) makes the configuration match the task exactly. The options that are left out go
        back to their default value or are removed.
      - C(overridden) does the same as C(replaced).
      - C(deleted) puts the role back to V(leaf) and removes the identifiers. O(config) is not needed.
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
- name: Make the switch a border leaf of a site
  ale.aos8.aos8_evpn_global:
    config:
      node_type: border-leaf
      site_id: '1.1'
      pod_id: 1
    state: merged

# Commands sent to the switch
# ---------------------------
# service bgp-evpn node-type border-leaf
# service bgp-evpn site-id 1.1 pod-id 1

- name: Change the pod only
  ale.aos8.aos8_evpn_global:
    config:
      pod_id: 2
    state: merged

# Commands sent to the switch
# ---------------------------
# no service bgp-evpn site-id
# service bgp-evpn site-id 1.1 pod-id 2

- name: Read the place of the switch in the fabric
  ale.aos8.aos8_evpn_global:
    state: gathered

- name: Make the switch a spine (the identifiers left out are removed)
  ale.aos8.aos8_evpn_global:
    config:
      node_type: spine
    state: replaced

# Commands sent to the switch
# ---------------------------
# no service bgp-evpn site-id
# service bgp-evpn node-type spine

- name: Make the switch a border spine, overridden state
  ale.aos8.aos8_evpn_global:
    config:
      node_type: border-spine
      site_id: '1.2'
      pod_id: 3
    state: overridden

# Commands sent to the switch
# ---------------------------
# service bgp-evpn node-type border-spine
# service bgp-evpn site-id 1.2 pod-id 3

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_evpn_global:
    config:
      node_type: super-spine
    state: rendered

# Value returned as rendered
# --------------------------
# - service bgp-evpn node-type super-spine

- name: Convert configuration lines into structured data
  ale.aos8.aos8_evpn_global:
    running_config: "service bgp-evpn node-type border-leaf \nservice bgp-evpn site-id 1.1 pod-id 1\n"
    state: parsed

# Value returned as parsed
# ------------------------
# node_type: border-leaf
# site_id: '1.1'
# pod_id: 1

- name: Remove the configuration
  ale.aos8.aos8_evpn_global:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no service bgp-evpn site-id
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
    - service bgp-evpn node-type border-leaf
    - service bgp-evpn site-id 1.1 pod-id 1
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
    node_type: border-leaf
    site_id: '1.1'
    pod_id: 1
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - service bgp-evpn node-type super-spine
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.evpn_global.evpn_global import (
    EvpnGlobalArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.evpn_global.evpn_global import (
    EvpnGlobal,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=EvpnGlobalArgs.argument_spec,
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

    result = EvpnGlobal(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
