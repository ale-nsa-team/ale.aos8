#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_interfaces
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_interfaces
short_description: Resource module to configure the settings of ports
description:
  - This module manages the description, the administrative state, the speed and the frame size of ports
    on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - It manages physical ports only. A port cannot be created or removed, so C(deleted) puts its settings
    back to their default value.
  - With C(state=overridden), and with C(state=deleted) without a configuration, the ports that were
    disabled are enabled again.
  - The values of O(config[].speed), O(config[].duplex) and O(config[].negotiate_auto) depend on the
    type of the port. The module returns the answer of the switch when it refuses a value.
  - AOS shows only the settings that do not have their default value. A port with no such setting is
    not in the gathered data.
options:
  config:
    description:
      - A list of ports.
    type: list
    elements: dict
    suboptions:
      name:
        description:
          - Port, as in V(1/1/1), or V(1/1/27A) for a port that is split.
        type: str
        required: true
      description:
        description:
          - Description of the port, 64 characters at most.
        type: str
      enabled:
        description:
          - Administrative state of the port. The default value is V(true).
        type: bool
      speed:
        description:
          - 'Speed in Mbps, as in V(1000), V(10000) or V(100000). V(max 1000) sets the highest speed
            of the negotiation. The default value is V(auto). Some fiber ports have no V(auto): to go
            back, give the speed of the port.'
        type: str
      duplex:
        description:
          - Duplex mode. The default value is V(auto).
        type: str
        choices:
          - full
          - half
          - auto
      mtu:
        description:
          - Highest size of an Ethernet frame, in bytes, from 1518 to 9216. The default value is V(9216).
            This is not the size of an IP packet, which is O(ale.aos8.aos8_vlans#module:config[].mtu).
        type: int
      negotiate_auto:
        description:
          - 'Negotiation of the speed and of the duplex mode with the other device. The default value
            is V(true). When it is V(false), give the speed and the duplex mode too: AOS uses 100 in
            half duplex without them on a copper port.'
        type: bool
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot interface) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) makes each given entry match the task exactly. Attributes that are left out go back
        to their default value.
      - C(overridden) makes every port of the switch match the task. The ports that are not in the task
        go back to their default values.
      - C(deleted) puts the given ports back to their default values. Without O(config), this is done
        for every port.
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
- name: Describe two ports and disable one
  ale.aos8.aos8_interfaces:
    config:
      - name: 1/1/20
        description: to spine 1
        enabled: true
      - name: 1/1/21
        description: not used
        enabled: false
    state: merged

# Commands sent to the switch
# ---------------------------
# interfaces port 1/1/20 alias "to spine 1"
# interfaces port 1/1/21 alias "not used"
# interfaces port 1/1/21 admin-state disable

- name: Set the speed and the frame size of a port
  ale.aos8.aos8_interfaces:
    config:
      - name: 1/1/20
        negotiate_auto: false
        speed: '1000'
        duplex: full
        mtu: 1518
    state: merged

# Commands sent to the switch
# ---------------------------
# interfaces port 1/1/20 autoneg disable
# interfaces port 1/1/20 duplex full
# interfaces port 1/1/20 speed 1000
# interfaces port 1/1/20 max-frame-size 1518

- name: Read the settings of the ports from the switch
  ale.aos8.aos8_interfaces:
    state: gathered

- name: Make a port match the task exactly
  ale.aos8.aos8_interfaces:
    config:
      - name: 1/1/20
        description: to spine 2
        duplex: auto
    state: replaced

# Commands sent to the switch
# ---------------------------
# interfaces port 1/1/20 alias "to spine 2"
# interfaces port 1/1/20 autoneg enable
# interfaces port 1/1/20 max-frame-size 9216

- name: Keep only these settings on the switch (every other port goes back to its default values)
  ale.aos8.aos8_interfaces:
    config:
      - name: 1/1/20
        description: to spine 2
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# interfaces port 1/1/21 alias ""
# interfaces port 1/1/21 admin-state enable

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_interfaces:
    config:
      - name: 1/1/27A
        description: to leaf 3
        mtu: 9000
    state: rendered

# Value returned as rendered
# --------------------------
# - interfaces port 1/1/27A alias "to leaf 3"
# - interfaces port 1/1/27A max-frame-size 9000

- name: Convert configuration lines into structured data
  ale.aos8.aos8_interfaces:
    running_config: |
      interfaces port 1/1/27A alias "to leaf 3"
      interfaces port 1/1/27A admin-state disable
    state: parsed

# Value returned as parsed
# ------------------------
# - name: 1/1/27A
#   description: to leaf 3
#   enabled: false

- name: Put a port back to its default values
  ale.aos8.aos8_interfaces:
    config:
      - name: 1/1/20
    state: deleted

# Commands sent to the switch
# ---------------------------
# interfaces port 1/1/20 alias ""

- name: Put every port back to its default values
  ale.aos8.aos8_interfaces:
    state: deleted

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# interfaces port 1/1/21 admin-state enable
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
    - interfaces port 1/1/20 alias "to spine 1"
    - interfaces port 1/1/21 alias "not used"
    - interfaces port 1/1/21 admin-state disable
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
    - name: 1/1/27A
      description: to leaf 3
      enabled: false
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - interfaces port 1/1/27A alias "to leaf 3"
    - interfaces port 1/1/27A max-frame-size 9000
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.interfaces.interfaces import (
    InterfacesArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.interfaces.interfaces import (
    Interfaces,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=InterfacesArgs.argument_spec,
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

    result = Interfaces(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
