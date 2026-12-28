#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_vrf
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_vrf
short_description: Resource module to configure VRF instances
description:
  - This module creates and removes VRF (Virtual Routing and Forwarding) instances on Alcatel-Lucent
    Enterprise OmniSwitch devices running AOS 8.
  - The default VRF always exists. It is never created or removed, and it is not part of the gathered
    data.
version_added: 1.2.0
author:
  - ALE AOS8 Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - Removing a VRF also removes everything configured in it, such as its IP interfaces. The switch does
    not ask for a confirmation.
  - AOS cannot change the profile or the VRRP option of an existing VRF. The module fails when a task
    asks for it.
options:
  config:
    description:
      - A list of VRF instances.
    type: list
    elements: dict
    suboptions:
      vrf_name:
        description:
          - Name of the VRF.
        type: str
        required: true
      create:
        description:
          - Creates the VRF when it does not exist.
          - With V(false), the module only checks that the VRF exists, and fails when it does not.
        type: bool
        default: true
      profile:
        description:
          - Profile of the VRF. The switch uses V(max) when it is left out.
          - V(low) is meant for a VRF that only uses static and imported routes.
          - The profile is chosen when the VRF is created.
        type: str
        choices:
          - max
          - low
      no_autoload_vrrp:
        description:
          - Does not load VRRP when a VRF with the V(max) profile is created.
          - It has no effect with the V(low) profile, which never loads VRRP.
        type: bool
      default:
        description:
          - Says that the entry is the default VRF, as O(config[].vrf_name=default) does.
          - No command is sent for the default VRF.
        type: bool
        default: false
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot chassis) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) does the same as C(merged), because the attributes of a VRF cannot be changed after
        its creation.
      - C(overridden) makes the whole resource match the task. Entries found on the switch that are
        not in the task are removed.
      - C(deleted) removes the given VRF instances and everything configured in them. Without O(config),
        every VRF except the default one is removed.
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
- name: Create two VRF instances
  ale.aos8.aos8_vrf:
    config:
      - vrf_name: RED
      - vrf_name: BLUE
        profile: low
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf create RED profile max
# vrf default
# vrf create BLUE profile low
# vrf default

- name: Create a VRF without VRRP
  ale.aos8.aos8_vrf:
    config:
      - vrf_name: GREEN
        create: true
        profile: max
        no_autoload_vrrp: true
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf create GREEN profile max no-autoload-vrrp
# vrf default

- name: Check that a VRF exists, without creating it
  ale.aos8.aos8_vrf:
    config:
      - vrf_name: RED
        create: false
    state: merged

# No command is sent: the switch already matches the task

- name: Replace a VRF
  ale.aos8.aos8_vrf:
    config:
      - vrf_name: RED
        profile: max
    state: replaced

# No command is sent: the switch already matches the task

- name: Read the VRF instances from the switch
  ale.aos8.aos8_vrf:
    state: gathered

- name: Keep only RED and BLUE (every other VRF except the default one is removed)
  ale.aos8.aos8_vrf:
    config:
      - vrf_name: RED
      - vrf_name: BLUE
        profile: low
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no vrf GREEN

- name: Show the commands for a VRF without connecting to the switch
  ale.aos8.aos8_vrf:
    config:
      - vrf_name: BLACK
        profile: low
    state: rendered

# Value returned as rendered
# --------------------------
# - vrf create BLACK profile low
# - vrf default

- name: Convert configuration lines into structured data
  ale.aos8.aos8_vrf:
    running_config: |
      vrf create RED profile max
      vrf create GREEN profile max no-autoload-vrrp
      vrf default
    state: parsed

# Value returned as parsed
# ------------------------
# - vrf_name: RED
#   create: true
#   profile: max
#   no_autoload_vrrp: false
#   default: false
# - vrf_name: GREEN
#   create: true
#   profile: max
#   no_autoload_vrrp: true
#   default: false

- name: Remove a VRF and everything configured in it
  ale.aos8.aos8_vrf:
    config:
      - vrf_name: RED
    state: deleted

# Commands sent to the switch
# ---------------------------
# no vrf RED

- name: Remove every VRF except the default one
  ale.aos8.aos8_vrf:
    state: deleted

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no vrf BLUE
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
    - vrf create RED profile max
    - vrf default
    - vrf create BLUE profile low
    - vrf default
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
      create: true
      profile: max
      no_autoload_vrrp: false
      default: false
    - vrf_name: GREEN
      create: true
      profile: max
      no_autoload_vrrp: true
      default: false
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vrf create BLACK profile low
    - vrf default
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.vrf.vrf import (
    VrfArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.vrf.vrf import (
    Vrf,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=VrfArgs.argument_spec,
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

    result = Vrf(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
