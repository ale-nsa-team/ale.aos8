#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_ip_ospf_admin_state
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_ip_ospf_admin_state
short_description: Resource module to enable or disable OSPF in a VRF
description:
  - This module enables or disables OSPF in a VRF on Alcatel-Lucent Enterprise OmniSwitch devices running
    AOS 8.
version_added: 1.2.0
author:
  - Samuel Yip Kah Yean (@samuelyip74)
  - Mathias Guillemot (@mathias-gt)
notes:
  - In new playbooks, prefer M(ale.aos8.aos8_ospfv2), which has the options of several modules in one.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - OSPF must be loaded in the VRF. M(ale.aos8.aos8_ip_load_ospf) loads it.
  - AOS removes this setting from its configuration when it has its default value, so C(deleted) sets
    the default value. It is V(disable).
options:
  config:
    description:
      - The state of OSPF. It applies to one VRF.
    type: dict
    suboptions:
      admin_state:
        description:
          - Enables or disables OSPF.
        type: str
        choices:
          - enable
          - disable
        default: enable
      vrf_name:
        description:
          - Name of the VRF. The default VRF is used when it is left out.
        type: str
      default:
        description:
          - Says that the entry is in the default VRF, which is the case when O(config.vrf_name) is
            left out.
        type: bool
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot ospf) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) does the same as C(merged).
      - C(overridden) does the same as C(merged).
      - C(deleted) puts the setting back to its default value, in the VRF given in O(config) or in the
        default VRF.
      - C(gathered) reads the configuration of the VRF given in O(config) from the switch, or of the
        default VRF, and returns it as RV(gathered). Nothing is changed.
      - C(rendered) returns the commands for the given configuration as RV(rendered), without connecting
        to the switch.
      - C(parsed) converts the text given in O(running_config) into structured data for the default
        VRF, returned as RV(parsed), without connecting to the switch.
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
- name: Enable OSPF in the default VRF
  ale.aos8.aos8_ip_ospf_admin_state:
    config:
      admin_state: enable
    state: merged

# Commands sent to the switch
# ---------------------------
# ip ospf admin-state enable

- name: Enable OSPF in a VRF
  ale.aos8.aos8_ip_ospf_admin_state:
    config:
      admin_state: enable
      vrf_name: RED
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED ip ospf admin-state enable

- name: Read the state in the default VRF
  ale.aos8.aos8_ip_ospf_admin_state:
    state: gathered

- name: Read the state in a VRF
  ale.aos8.aos8_ip_ospf_admin_state:
    config:
      vrf_name: RED
    state: gathered

- name: Disable OSPF in a VRF, replaced state
  ale.aos8.aos8_ip_ospf_admin_state:
    config:
      admin_state: disable
      vrf_name: RED
    state: replaced

# Commands sent to the switch
# ---------------------------
# vrf RED ip ospf admin-state disable

- name: Disable OSPF in the default VRF, overridden state
  ale.aos8.aos8_ip_ospf_admin_state:
    config:
      admin_state: disable
      default: true
    state: overridden

# Commands sent to the switch
# ---------------------------
# ip ospf admin-state disable

- name: Put the state back to its default value
  ale.aos8.aos8_ip_ospf_admin_state:
    state: deleted

# Commands sent to the switch
# ---------------------------
# ip ospf admin-state disable

- name: Put the state back to its default value in a VRF
  ale.aos8.aos8_ip_ospf_admin_state:
    config:
      vrf_name: RED
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf RED ip ospf admin-state disable

- name: Show the command without connecting to the switch
  ale.aos8.aos8_ip_ospf_admin_state:
    config:
      admin_state: enable
      vrf_name: BLUE
    state: rendered

# Value returned as rendered
# --------------------------
# - vrf BLUE ip ospf admin-state enable

- name: Convert configuration lines into structured data
  ale.aos8.aos8_ip_ospf_admin_state:
    running_config: |
      ip ospf admin-state enable
      vrf RED ip ospf admin-state enable
    state: parsed

# Value returned as parsed
# ------------------------
# admin_state: enable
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
    - ip ospf admin-state enable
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
    admin_state: enable
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vrf BLUE ip ospf admin-state enable
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_ospf_admin_state.ip_ospf_admin_state import (
    IpOspfAdminStateArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.ip_ospf_admin_state.ip_ospf_admin_state import (
    IpOspfAdminState,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IpOspfAdminStateArgs.argument_spec,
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

    result = IpOspfAdminState(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
