#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_lacp_interfaces
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_lacp_interfaces
short_description: Resource module to configure the LACP options of ports
description:
  - This module manages the LACP options of the ports of dynamic link aggregates on Alcatel-Lucent Enterprise
    OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The port must be in LACP. M(ale.aos8.aos8_lag_interfaces) puts it in a link aggregate and gives
    it its key. This module never takes a port out of its link aggregate.
  - AOS cannot change the key of the partner. The module takes the port out of LACP and puts it back
    with all its options, which interrupts its traffic.
options:
  config:
    description:
      - A list of ports.
    type: list
    elements: dict
    suboptions:
      name:
        description:
          - Port, as in V(1/1/1).
        type: str
        required: true
      port_priority:
        description:
          - Priority of the port.
        type: int
      mode:
        description:
          - V(active) sends LACP packets first, V(passive) only answers. The default value is V(active).
        type: str
        choices:
          - active
          - passive
      rate:
        description:
          - V(fast) asks the partner for a packet every second, V(normal) every 30 seconds. The default
            value is V(fast).
        type: str
        choices:
          - fast
          - normal
      system:
        description:
          - This switch, as the partner sees it on the port.
        type: dict
        suboptions:
          priority:
            description:
              - System priority.
            type: int
          address:
            description:
              - MAC address used as system ID.
            type: str
      partner:
        description:
          - The remote port, when it does not use LACP.
        type: dict
        suboptions:
          system_address:
            description:
              - MAC address of the remote system.
            type: str
          system_priority:
            description:
              - System priority of the remote system.
            type: int
          key:
            description:
              - Administrative key of the remote port.
            type: int
          port:
            description:
              - Number of the remote port.
            type: int
          port_priority:
            description:
              - Priority of the remote port.
            type: int
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot linkagg) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) makes each given entry match the task exactly. Attributes that are left out go back
        to their default value.
      - C(overridden) makes the whole resource match the task. The LACP ports that are not in the task
        go back to the default values.
      - C(deleted) puts the options of the given ports back to their default value. Without O(config),
        this is done for every LACP port.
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
- name: Set the LACP options of ports
  ale.aos8.aos8_lacp_interfaces:
    config:
      - name: 1/1/5
        port_priority: 50
      - name: 1/1/6
        rate: normal
        system:
          priority: 65
    state: merged

# Commands sent to the switch
# ---------------------------
# linkagg lacp port 1/1/5 actor port-priority 50
# linkagg lacp port 1/1/6 actor system-priority 65
# no linkagg lacp port 1/1/6 actor admin-state timeout

- name: Describe a partner that does not use LACP (the port is put in LACP again)
  ale.aos8.aos8_lacp_interfaces:
    config:
      - name: 1/1/7
        port_priority: 100
        mode: passive
        rate: normal
        system:
          priority: 65
          address: 00:20:da:81:d5:b0
        partner:
          system_address: 00:20:da:81:d5:b1
          system_priority: 66
          key: 7
          port: 9
          port_priority: 101
    state: merged

# Commands sent to the switch
# ---------------------------
# no linkagg lacp port 1/1/7
# linkagg lacp port 1/1/7 actor admin-key 40
# linkagg lacp port 1/1/7 actor system-id 00:20:da:81:d5:b0
# linkagg lacp port 1/1/7 actor system-priority 65
# linkagg lacp port 1/1/7 actor port-priority 100
# linkagg lacp port 1/1/7 partner admin-system-id 00:20:da:81:d5:b1
# linkagg lacp port 1/1/7 partner admin-key 7
# linkagg lacp port 1/1/7 partner admin-system-priority 66
# linkagg lacp port 1/1/7 partner admin-port 9
# linkagg lacp port 1/1/7 partner admin-port-priority 101
# no linkagg lacp port 1/1/7 actor admin-state active timeout

- name: Read the LACP options from the switch
  ale.aos8.aos8_lacp_interfaces:
    state: gathered

- name: Make a port match the task exactly (the options left out go back to their default value)
  ale.aos8.aos8_lacp_interfaces:
    config:
      - name: 1/1/6
        port_priority: 60
    state: replaced

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no linkagg lacp port 1/1/6 actor system-priority
# linkagg lacp port 1/1/6 actor port-priority 60
# linkagg lacp port 1/1/6 actor admin-state active timeout aggregate

- name: Keep the options of one port only
  ale.aos8.aos8_lacp_interfaces:
    config:
      - name: 1/1/6
        port_priority: 60
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no linkagg lacp port 1/1/5 actor port-priority
# no linkagg lacp port 1/1/7
# linkagg lacp port 1/1/7 actor admin-key 40

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_lacp_interfaces:
    config:
      - name: 1/1/1
        mode: passive
    state: rendered

# Value returned as rendered
# --------------------------
# - no linkagg lacp port 1/1/1 actor admin-state active

- name: Convert configuration lines into structured data
  ale.aos8.aos8_lacp_interfaces:
    running_config: "linkagg lacp port 1/1/1 actor admin-key 5\nlinkagg lacp port 1/1/1 actor port-priority\
      \ 9\nno linkagg lacp port 1/1/1 actor admin-state active \n"
    state: parsed

# Value returned as parsed
# ------------------------
# - name: 1/1/1
#   port_priority: 9
#   mode: passive
#   rate: fast

- name: Put the options of a port back to their default value
  ale.aos8.aos8_lacp_interfaces:
    config:
      - name: 1/1/6
    state: deleted

# Commands sent to the switch
# ---------------------------
# no linkagg lacp port 1/1/6 actor port-priority

- name: Put the options of every port back to their default value
  ale.aos8.aos8_lacp_interfaces:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no linkagg lacp port 1/1/5 actor port-priority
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
    - linkagg lacp port 1/1/5 actor port-priority 50
    - linkagg lacp port 1/1/6 actor system-priority 65
    - no linkagg lacp port 1/1/6 actor admin-state timeout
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
    - name: 1/1/1
      port_priority: 9
      mode: passive
      rate: fast
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - no linkagg lacp port 1/1/1 actor admin-state active
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.lacp_interfaces.lacp_interfaces import (
    LacpInterfacesArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.lacp_interfaces.lacp_interfaces import (
    LacpInterfaces,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=LacpInterfacesArgs.argument_spec,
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

    result = LacpInterfaces(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
