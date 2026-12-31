#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_bfd_global
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_bfd_global
short_description: Resource module to configure BFD on the switch
description:
  - This module manages the timers and the administrative state of BFD on Alcatel-Lucent Enterprise
    OmniSwitch devices running AOS 8, in the default VRF and in other VRFs.
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - 'AOS changes the timers only while BFD is disabled. The module does not stop the sessions by itself:
    give O(config.admin_state=disable) with the change, then enable BFD again.'
  - The timers are the default ones of the interfaces. M(ale.aos8.aos8_bfd_interfaces) changes them
    for one interface.
options:
  config:
    description:
      - The configuration of BFD.
    type: dict
    suboptions:
      transmit:
        description:
          - Shortest time between two control packets sent, in milliseconds, from 100 to 999. The default
            value is 300.
        type: int
      receive:
        description:
          - Shortest time between two control packets received, in milliseconds, from 100 to 999. The
            default value is 300.
        type: int
      multiplier:
        description:
          - Number of lost packets after which a session is down, from 3 to 255. The default value is
            3.
        type: int
      echo_interval:
        description:
          - Time between two echo packets, in milliseconds, from 100 to 999. The default value is 300.
        type: int
      admin_state:
        description:
          - Administrative state of BFD. The default value is V(disable).
        type: str
        choices:
          - enable
          - disable
      vrfs:
        description:
          - BFD in other VRFs.
        type: list
        elements: dict
        suboptions:
          vrf:
            description:
              - Name of the VRF.
            type: str
            required: true
          admin_state:
            description:
              - Administrative state of BFD in the VRF. The default value is V(disable).
            type: str
            choices:
              - enable
              - disable
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot bfd) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) makes BFD match the task exactly, in the VRFs of the task. The options that are
        left out go back to their default value.
      - C(overridden) does the same, and disables BFD in the VRFs that are not in the task.
      - C(deleted) disables BFD and puts every option back to its default value, in every VRF. With
        O(config), only in the VRFs of the task.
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
- name: Set the timers of BFD and enable it, in the default VRF and in another one
  ale.aos8.aos8_bfd_global:
    config:
      transmit: 200
      receive: 250
      multiplier: 5
      echo_interval: 400
      admin_state: enable
      vrfs:
        - vrf: RED
          admin_state: enable
    state: merged

# Commands sent to the switch
# ---------------------------
# ip bfd transmit 200
# ip bfd receive 250
# ip bfd multiplier 5
# ip bfd echo-interval 400
# ip bfd admin-state enable
# vrf RED ip bfd admin-state enable

- name: Change a timer (BFD is disabled first)
  ale.aos8.aos8_bfd_global:
    config:
      transmit: 350
      admin_state: disable
    state: merged

# Commands sent to the switch
# ---------------------------
# ip bfd admin-state disable
# ip bfd transmit 350

- name: Read the configuration of BFD from the switch
  ale.aos8.aos8_bfd_global:
    state: gathered

- name: Make BFD match the task exactly in the default VRF
  ale.aos8.aos8_bfd_global:
    config:
      receive: 250
      admin_state: enable
    state: replaced

# Commands sent to the switch
# ---------------------------
# ip bfd echo-interval 300
# ip bfd multiplier 3
# ip bfd transmit 300
# ip bfd admin-state enable

- name: Keep only this configuration of BFD, in every VRF
  ale.aos8.aos8_bfd_global:
    config:
      receive: 250
      admin_state: enable
    state: overridden

# Commands sent to the switch
# ---------------------------
# vrf RED ip bfd admin-state disable

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_bfd_global:
    config:
      transmit: 100
      vrfs:
        - vrf: BLUE
          admin_state: enable
    state: rendered

# Value returned as rendered
# --------------------------
# - ip bfd transmit 100
# - vrf BLUE ip bfd admin-state enable

- name: Convert configuration lines into structured data
  ale.aos8.aos8_bfd_global:
    running_config: |
      ip bfd interface "t20" transmit 200
      ip bfd transmit 400
      ip bfd admin-state enable
    state: parsed

# Value returned as parsed
# ------------------------
# transmit: 400
# admin_state: enable

- name: Disable BFD in one VRF (the default VRF does not change)
  ale.aos8.aos8_bfd_global:
    config:
      vrfs:
        - vrf: RED
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf RED ip bfd admin-state disable

- name: Put every option of BFD back to its default value
  ale.aos8.aos8_bfd_global:
    state: deleted

# Commands sent to the switch
# ---------------------------
# ip bfd admin-state disable
# ip bfd receive 300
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
    - ip bfd transmit 200
    - ip bfd receive 250
    - ip bfd multiplier 5
    - ip bfd echo-interval 400
    - ip bfd admin-state enable
    - vrf RED ip bfd admin-state enable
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
    transmit: 400
    admin_state: enable
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - ip bfd transmit 100
    - vrf BLUE ip bfd admin-state enable
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.bfd_global.bfd_global import (
    BfdGlobalArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.bfd_global.bfd_global import (
    BfdGlobal,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=BfdGlobalArgs.argument_spec,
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

    result = BfdGlobal(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
