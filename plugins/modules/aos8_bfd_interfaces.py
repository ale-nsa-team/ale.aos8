#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_bfd_interfaces
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_bfd_interfaces
short_description: Resource module to configure BFD interfaces
description:
  - This module manages the BFD interfaces, with all their options, on Alcatel-Lucent Enterprise OmniSwitch
    devices running AOS 8.
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The IP interface must exist.
  - AOS changes the timers only while the interface is disabled. The module disables it, makes the change
    and enables it again.
  - The default timers of an interface are the ones that M(ale.aos8.aos8_bfd_global) sets for the switch.
  - Removing an interface from BFD removes its BFD options. The IP interface stays.
options:
  config:
    description:
      - A list of BFD interfaces.
    type: list
    elements: dict
    suboptions:
      name:
        description:
          - Name of the IP interface. It is case sensitive and can contain spaces.
        type: str
        required: true
      vrf:
        description:
          - Name of the VRF. The default VRF is used when it is left out.
        type: str
      transmit:
        description:
          - Shortest time between two control packets sent, in milliseconds, from 100 to 999.
        type: int
      receive:
        description:
          - Shortest time between two control packets received, in milliseconds, from 100 to 999.
        type: int
      multiplier:
        description:
          - Number of lost packets after which the session is down, from 3 to 255.
        type: int
      echo_interval:
        description:
          - Time between two echo packets, in milliseconds, from 100 to 999.
        type: int
      admin_state:
        description:
          - Administrative state of the BFD interface. The default value is V(disable).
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
      - C(replaced) makes each given entry match the task exactly. Attributes that are left out go back
        to their default value.
      - C(overridden) makes the whole resource match the task. BFD interfaces found on the switch that
        are not in the task are removed from BFD, in every VRF.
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
- name: Configure BFD interfaces
  ale.aos8.aos8_bfd_interfaces:
    config:
      - name: val 31
        transmit: 200
        receive: 250
        multiplier: 5
        echo_interval: 400
        admin_state: enable
      - name: red33
        vrf: RED
        admin_state: enable
    state: merged

# Commands sent to the switch
# ---------------------------
# ip bfd interface "val 31"
# ip bfd interface "val 31" transmit 200
# ip bfd interface "val 31" receive 250
# ip bfd interface "val 31" multiplier 5
# ip bfd interface "val 31" echo-interval 400
# ip bfd interface "val 31" admin-state enable
# vrf RED ip bfd interface "red33"
# vrf RED ip bfd interface "red33" admin-state enable

- name: Give an existing interface and a new one in the same list
  ale.aos8.aos8_bfd_interfaces:
    config:
      - name: val 31
        transmit: 200
      - name: val32
        transmit: 300
        admin_state: disable
    state: merged

# Commands sent to the switch
# ---------------------------
# ip bfd interface "val32"

- name: Change a timer (the interface is disabled during the change)
  ale.aos8.aos8_bfd_interfaces:
    config:
      - name: val 31
        transmit: 350
    state: merged

# Commands sent to the switch
# ---------------------------
# ip bfd interface "val 31" admin-state disable
# ip bfd interface "val 31" transmit 350
# ip bfd interface "val 31" admin-state enable

- name: Read the BFD interfaces from the switch
  ale.aos8.aos8_bfd_interfaces:
    state: gathered

- name: Make an interface match the task exactly (the timers left out are the ones of the switch)
  ale.aos8.aos8_bfd_interfaces:
    config:
      - name: val 31
        receive: 250
        admin_state: enable
    state: replaced

# Commands sent to the switch
# ---------------------------
# ip bfd interface "val 31" admin-state disable
# ip bfd interface "val 31" transmit 300
# ip bfd interface "val 31" multiplier 3
# ip bfd interface "val 31" echo-interval 300
# ip bfd interface "val 31" admin-state enable

- name: Keep only one BFD interface (every other one is removed)
  ale.aos8.aos8_bfd_interfaces:
    config:
      - name: val32
        admin_state: enable
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no ip bfd interface "val 31"
# vrf RED no ip bfd interface "red33"
# ip bfd interface "val32" admin-state enable

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_bfd_interfaces:
    config:
      - name: users
        vrf: BLUE
        multiplier: 4
        admin_state: enable
    state: rendered

# Value returned as rendered
# --------------------------
# - vrf BLUE ip bfd interface "users"
# - vrf BLUE ip bfd interface "users" multiplier 4
# - vrf BLUE ip bfd interface "users" admin-state enable

- name: Convert configuration lines into structured data
  ale.aos8.aos8_bfd_interfaces:
    running_config: "ip bfd interface \"t20\" \nip bfd interface \"t20\" transmit 200\nip bfd interface\
      \ \"t20\" admin-state enable\n"
    state: parsed

# Value returned as parsed
# ------------------------
# - name: t20
#   transmit: 200
#   admin_state: enable

- name: Remove an interface from BFD
  ale.aos8.aos8_bfd_interfaces:
    config:
      - name: val32
    state: deleted

# Commands sent to the switch
# ---------------------------
# no ip bfd interface "val32"

- name: Remove every interface from BFD
  ale.aos8.aos8_bfd_interfaces:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no ip bfd interface "val 31"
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
    - ip bfd interface "val 31"
    - ip bfd interface "val 31" transmit 200
    - ip bfd interface "val 31" receive 250
    - ip bfd interface "val 31" multiplier 5
    - ip bfd interface "val 31" echo-interval 400
    - ip bfd interface "val 31" admin-state enable
    - vrf RED ip bfd interface "red33"
    - vrf RED ip bfd interface "red33" admin-state enable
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
    - name: t20
      transmit: 200
      admin_state: enable
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vrf BLUE ip bfd interface "users"
    - vrf BLUE ip bfd interface "users" multiplier 4
    - vrf BLUE ip bfd interface "users" admin-state enable
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.bfd_interfaces.bfd_interfaces import (
    BfdInterfacesArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.bfd_interfaces.bfd_interfaces import (
    BfdInterfaces,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=BfdInterfacesArgs.argument_spec,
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

    result = BfdInterfaces(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
