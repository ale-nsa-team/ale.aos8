#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_linkagg_lacp_port_actor_admin_key
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_linkagg_lacp_port_actor_admin_key
short_description: Resource module to configure LACP ports
description:
  - This module manages the ports of dynamic (LACP) link aggregates on Alcatel-Lucent Enterprise OmniSwitch
    devices running AOS 8. A port joins the link aggregate that has the same administrative key.
version_added: 1.2.0
author:
  - Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - In new playbooks, prefer M(ale.aos8.aos8_lacp_interfaces), which has the options of several modules
    in one.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - AOS cannot change the administrative key of a port, or the one of its partner. The module removes
    the port from LACP and adds it again with all its attributes.
  - AOS refuses a port that has other configuration, such as a tagged VLAN.
options:
  config:
    description:
      - A list of LACP ports.
    type: list
    elements: dict
    suboptions:
      port:
        description:
          - Port, as in C(1/1/1).
        type: str
        required: true
      port_range_end:
        description:
          - Last port of a range that starts with O(config[].port), as in V(5) for ports C(1/1/1) to
            C(1/1/5).
        type: str
      actor_admin_key:
        description:
          - Administrative key, from 1 to 65535. It is needed for a new LACP port.
        type: int
      actor_admin_state:
        description:
          - States of the port sent to the remote system. The given list replaces the current one.
          - V(none) sets the default states, V(active), V(timeout) and V(aggregate). The switch sets
            the other states itself, so they are accepted and ignored.
        type: list
        elements: str
        choices:
          - active
          - timeout
          - aggregate
          - synchronize
          - collect
          - distribute
          - default
          - expire
          - none
      actor_system_id:
        description:
          - MAC address used as system ID of this switch on the port.
        type: str
      actor_system_priority:
        description:
          - System priority of this switch on the port.
        type: int
      partner_admin_system_id:
        description:
          - MAC address of the remote system.
        type: str
      partner_admin_key:
        description:
          - Administrative key of the remote port.
        type: int
      partner_admin_system_priority:
        description:
          - System priority of the remote system.
        type: int
      partner_admin_state:
        description:
          - States of the remote port. The given list replaces the current one.
          - V(none) sets the default state, V(aggregate), which the partner always has. The switch sets
            V(collect), V(distribute), V(default) and V(expire) itself, so they are accepted and ignored.
        type: list
        elements: str
        choices:
          - active
          - timeout
          - aggregate
          - synchronize
          - collect
          - distribute
          - default
          - expire
          - none
      actor_port_priority:
        description:
          - Priority of the port.
        type: int
      partner_admin_port:
        description:
          - Port number of the remote port.
        type: int
      partner_admin_port_priority:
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
      - C(overridden) makes the whole resource match the task. Entries found on the switch that are
        not in the task are removed.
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
- name: Put ports in LACP link aggregates
  ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
    config:
      - port: 1/1/5
        port_range_end: '6'
        actor_admin_key: 40
      - port: 1/1/7
        actor_admin_key: 41
        actor_admin_state:
          - active
          - aggregate
        actor_system_id: 00:20:da:81:d5:b0
        actor_system_priority: 65
        actor_port_priority: 100
        partner_admin_system_id: 00:20:da:81:d5:b1
        partner_admin_key: 7
        partner_admin_system_priority: 66
        partner_admin_state:
          - active
          - aggregate
        partner_admin_port: 7
        partner_admin_port_priority: 101
    state: merged

# Commands sent to the switch
# ---------------------------
# linkagg lacp port 1/1/5 actor admin-key 40
# linkagg lacp port 1/1/6 actor admin-key 40
# linkagg lacp port 1/1/7 actor admin-key 41
# linkagg lacp port 1/1/7 actor system-id 00:20:da:81:d5:b0
# linkagg lacp port 1/1/7 actor system-priority 65
# linkagg lacp port 1/1/7 actor port-priority 100
# linkagg lacp port 1/1/7 partner admin-system-id 00:20:da:81:d5:b1
# linkagg lacp port 1/1/7 partner admin-key 7
# linkagg lacp port 1/1/7 partner admin-system-priority 66
# linkagg lacp port 1/1/7 partner admin-port 7
# linkagg lacp port 1/1/7 partner admin-port-priority 101
# no linkagg lacp port 1/1/7 actor admin-state timeout
# linkagg lacp port 1/1/7 partner admin-state active aggregate

- name: Give an existing port and a new one in the same list
  ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
    config:
      - port: 1/1/5
        actor_admin_key: 40
      - port: 1/1/8
        actor_admin_key: 41
    state: merged

# Commands sent to the switch
# ---------------------------
# linkagg lacp port 1/1/8 actor admin-key 41

- name: Change the administrative key of a port (the port is added again)
  ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
    config:
      - port: 1/1/7
        actor_admin_key: 40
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
# linkagg lacp port 1/1/7 partner admin-port 7
# linkagg lacp port 1/1/7 partner admin-port-priority 101
# no linkagg lacp port 1/1/7 actor admin-state timeout
# linkagg lacp port 1/1/7 partner admin-state active aggregate

- name: Change states and priorities of a port
  ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
    config:
      - port: 1/1/7
        actor_admin_state:
          - none
        actor_port_priority: 7
        partner_admin_state:
          - timeout
          - synchronize
    state: merged

# Commands sent to the switch
# ---------------------------
# linkagg lacp port 1/1/7 actor port-priority 7
# linkagg lacp port 1/1/7 actor admin-state active timeout aggregate
# linkagg lacp port 1/1/7 partner admin-state timeout aggregate synchronize

- name: Leave two default states out
  ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
    config:
      - port: 1/1/8
        actor_admin_state:
          - aggregate
    state: merged

# Commands sent to the switch
# ---------------------------
# no linkagg lacp port 1/1/8 actor admin-state active timeout

- name: Read the LACP ports from the switch
  ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
    state: gathered

- name: Make a port match the task exactly
  ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
    config:
      - port: 1/1/7
        actor_admin_key: 40
        partner_admin_key: 7
    state: replaced

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no linkagg lacp port 1/1/7 actor system-id
# no linkagg lacp port 1/1/7 partner admin-port
# linkagg lacp port 1/1/7 partner admin-state aggregate

- name: Keep only one LACP port (every other one is removed)
  ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
    config:
      - port: 1/1/5
        actor_admin_key: 40
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no linkagg lacp port 1/1/6
# no linkagg lacp port 1/1/7
# no linkagg lacp port 1/1/8

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
    config:
      - port: 1/1/1
        actor_admin_key: 5
    state: rendered

# Value returned as rendered
# --------------------------
# - linkagg lacp port 1/1/1 actor admin-key 5

- name: Convert configuration lines into structured data
  ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
    running_config: "linkagg lacp port 1/1/1 actor admin-key 5\nno linkagg lacp port 1/1/1 actor admin-state\
      \ active \nlinkagg lacp port 1/1/2 actor admin-key 6\n"
    state: parsed

# Value returned as parsed
# ------------------------
# - port: 1/1/1
#   actor_admin_key: 5
#   actor_admin_state:
#     - timeout
#     - aggregate
# - port: 1/1/2
#   actor_admin_key: 6

- name: Remove a port from LACP
  ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
    config:
      - port: 1/1/5
    state: deleted

# Commands sent to the switch
# ---------------------------
# no linkagg lacp port 1/1/5

- name: Remove every port from LACP
  ale.aos8.aos8_linkagg_lacp_port_actor_admin_key:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no linkagg lacp port 1/1/9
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
    - linkagg lacp port 1/1/5 actor admin-key 40
    - linkagg lacp port 1/1/6 actor admin-key 40
    - linkagg lacp port 1/1/7 actor admin-key 41
    - linkagg lacp port 1/1/7 actor system-id 00:20:da:81:d5:b0
    - linkagg lacp port 1/1/7 actor system-priority 65
    - linkagg lacp port 1/1/7 actor port-priority 100
    - linkagg lacp port 1/1/7 partner admin-system-id 00:20:da:81:d5:b1
    - linkagg lacp port 1/1/7 partner admin-key 7
    - linkagg lacp port 1/1/7 partner admin-system-priority 66
    - linkagg lacp port 1/1/7 partner admin-port 7
    - linkagg lacp port 1/1/7 partner admin-port-priority 101
    - no linkagg lacp port 1/1/7 actor admin-state timeout
    - linkagg lacp port 1/1/7 partner admin-state active aggregate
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
    - port: 1/1/1
      actor_admin_key: 5
      actor_admin_state:
        - timeout
        - aggregate
    - port: 1/1/2
      actor_admin_key: 6
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - linkagg lacp port 1/1/1 actor admin-key 5
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.linkagg_lacp_port_actor_admin_key.linkagg_lacp_port_actor_admin_key import (
    LinkaggLacpPortActorAdminKeyArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.linkagg_lacp_port_actor_admin_key.linkagg_lacp_port_actor_admin_key import (
    LinkaggLacpPortActorAdminKey,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=LinkaggLacpPortActorAdminKeyArgs.argument_spec,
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

    result = LinkaggLacpPortActorAdminKey(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
