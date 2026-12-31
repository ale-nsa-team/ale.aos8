#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_ip_bgp_admin_state
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_ip_bgp_admin_state
short_description: Resource module to configure the administrative state of BGP
description:
  - This module manages the administrative state of BGP of the default VRF on Alcatel-Lucent Enterprise
    OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - ALE AOS8 Collection (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - This module manages one setting. In new playbooks, prefer M(ale.aos8.aos8_bgp_global), which manages
    the whole configuration.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - BGP must be loaded. M(ale.aos8.aos8_ip_load_bgp) loads it.
  - Disabling BGP stops every BGP session of the default VRF.
  - AOS removes this setting from its configuration when it has its default value, so C(deleted) sets
    the default value. It is V(disable).
options:
  config:
    description:
      - The administrative state of BGP.
    type: dict
    suboptions:
      admin_state:
        description:
          - Enables or disables BGP.
          - It is needed, except with O(state=deleted).
        type: str
        choices:
          - enable
          - disable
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
      - C(replaced) does the same as C(merged).
      - C(overridden) does the same as C(merged).
      - C(deleted) sets the default value. O(config) is not needed.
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
- name: Set the administrative state of BGP
  ale.aos8.aos8_ip_bgp_admin_state:
    config:
      admin_state: enable
    state: merged

# Commands sent to the switch
# ---------------------------
# ip bgp admin-state enable

- name: Change the administrative state of BGP, replaced state
  ale.aos8.aos8_ip_bgp_admin_state:
    config:
      admin_state: disable
    state: replaced

# Commands sent to the switch
# ---------------------------
# ip bgp admin-state disable

- name: Change it back, overridden state
  ale.aos8.aos8_ip_bgp_admin_state:
    config:
      admin_state: enable
    state: overridden

# Commands sent to the switch
# ---------------------------
# ip bgp admin-state enable

- name: Read the administrative state of BGP from the switch
  ale.aos8.aos8_ip_bgp_admin_state:
    state: gathered

- name: Put it back to its default value
  ale.aos8.aos8_ip_bgp_admin_state:
    state: deleted

# Commands sent to the switch
# ---------------------------
# ip bgp admin-state disable

- name: Show the command without connecting to the switch
  ale.aos8.aos8_ip_bgp_admin_state:
    config:
      admin_state: enable
    state: rendered

# Value returned as rendered
# --------------------------
# - ip bgp admin-state enable

- name: Convert configuration lines into structured data
  ale.aos8.aos8_ip_bgp_admin_state:
    running_config: |
      ip load bgp
      ip bgp admin-state enable
      vrf RED ip bgp admin-state disable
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
    admin_state: enable
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - ip bgp admin-state enable
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_bgp_admin_state.ip_bgp_admin_state import (
    IpBgpAdminStateArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.ip_bgp_admin_state.ip_bgp_admin_state import (
    IpBgpAdminState,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IpBgpAdminStateArgs.argument_spec,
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

    result = IpBgpAdminState(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
