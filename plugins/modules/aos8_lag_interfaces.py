#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_lag_interfaces
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_lag_interfaces
short_description: Resource module to configure link aggregates and their ports
description:
  - This module manages link aggregates, static or with LACP, and the ports that belong to them, on
    Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - AOS cannot change the size or the type of a link aggregate. The module removes the link aggregate
    and creates it again with its ports. Check the VLANs, router ports and services that use it.
  - AOS refuses a port that has other configuration, such as a tagged VLAN.
  - M(ale.aos8.aos8_lacp_interfaces) manages the LACP options of the ports.
options:
  config:
    description:
      - A list of link aggregates.
    type: list
    elements: dict
    suboptions:
      agg_id:
        description:
          - Number of the link aggregate.
        type: int
        required: true
      type:
        description:
          - V(lacp) for a dynamic link aggregate. It is needed to create one.
        type: str
        choices:
          - static
          - lacp
      size:
        description:
          - Highest number of ports. It is needed to create a link aggregate.
        type: int
      name:
        description:
          - Name of the link aggregate.
        type: str
      hash:
        description:
          - How the traffic is shared between the ports. The default value is V(source-and-destination-ip).
        type: str
        choices:
          - source-mac
          - destination-mac
          - source-and-destination-mac
          - source-ip
          - destination-ip
          - source-and-destination-ip
          - tunnel-protocol
      admin_state:
        description:
          - Administrative state. The default value is V(enable).
        type: str
        choices:
          - enable
          - disable
      actor_admin_key:
        description:
          - Administrative key, from 1 to 65535, for V(lacp). A port joins the link aggregate that has
            the same key, so it is needed when O(config[].members) is given.
        type: int
      actor_system_id:
        description:
          - MAC address used as system ID of this switch, for V(lacp).
        type: str
      actor_system_priority:
        description:
          - System priority of this switch, for V(lacp).
        type: int
      partner_system_id:
        description:
          - MAC address of the remote system, for V(lacp).
        type: str
      partner_system_priority:
        description:
          - System priority of the remote system, for V(lacp).
        type: int
      partner_admin_key:
        description:
          - Administrative key of the remote system, for V(lacp).
        type: int
      members:
        description:
          - The ports of the link aggregate. With O(state=merged), the ones already in it stay. A port
            that is in another link aggregate moves.
        type: list
        elements: dict
        suboptions:
          member:
            description:
              - Port, as in V(1/1/1).
            type: str
            required: true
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
      - C(replaced) makes each given link aggregate match the task exactly. Ports that are not in the
        task leave it, and options that are left out are removed or go back to their default value.
      - C(overridden) does the same, and removes the link aggregates that are not in the task.
      - C(deleted) takes the ports out of the given link aggregates and removes them. Without O(config),
        every link aggregate is removed.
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
- name: Create a static link aggregate and an LACP one with their ports
  ale.aos8.aos8_lag_interfaces:
    config:
      - agg_id: 40
        members:
          - member: 1/1/5
          - member: 1/1/6
        type: static
        size: 4
        name: to rack 1
        hash: source-mac
      - agg_id: 41
        members:
          - member: 1/1/7
        type: lacp
        size: 2
        actor_admin_key: 41
        actor_system_priority: 100
    state: merged

# Commands sent to the switch
# ---------------------------
# linkagg static agg 40 size 4 hash source-mac
# linkagg static agg 40 name "to rack 1"
# linkagg lacp agg 41 size 2 actor admin-key 41 actor system-priority 100
# linkagg static port 1/1/5 agg 40
# linkagg static port 1/1/6 agg 40
# linkagg lacp port 1/1/7 actor admin-key 41

- name: Add a port and change an option
  ale.aos8.aos8_lag_interfaces:
    config:
      - agg_id: 40
        members:
          - member: 1/1/5
      - agg_id: 41
        members:
          - member: 1/1/8
        hash: destination-ip
        partner_system_priority: 55
    state: merged

# Commands sent to the switch
# ---------------------------
# linkagg lacp agg 41 partner system-priority 55
# linkagg lacp agg 41 hash destination-ip
# linkagg lacp port 1/1/8 actor admin-key 41

- name: Move a port from one link aggregate to the other
  ale.aos8.aos8_lag_interfaces:
    config:
      - agg_id: 41
        members:
          - member: 1/1/6
    state: merged

# Commands sent to the switch
# ---------------------------
# no linkagg static port 1/1/6
# linkagg lacp port 1/1/6 actor admin-key 41

- name: Read the link aggregates from the switch
  ale.aos8.aos8_lag_interfaces:
    state: gathered

- name: Make a link aggregate match the task exactly
  ale.aos8.aos8_lag_interfaces:
    config:
      - agg_id: 41
        members:
          - member: 1/1/7
        type: lacp
        size: 2
        actor_admin_key: 41
    state: replaced

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no linkagg lacp port 1/1/6
# no linkagg lacp port 1/1/8
# no linkagg lacp agg 41 actor system-priority
# linkagg lacp agg 41 hash source-and-destination-ip

- name: Change the size (the link aggregate is created again with its ports)
  ale.aos8.aos8_lag_interfaces:
    config:
      - agg_id: 40
        size: 8
        admin_state: enable
    state: merged

# Commands sent to the switch
# ---------------------------
# no linkagg static port 1/1/5
# no linkagg static agg 40
# linkagg static agg 40 size 8 hash source-mac admin-state enable
# linkagg static agg 40 name "to rack 1"
# linkagg static port 1/1/5 agg 40

- name: Keep only one link aggregate (every other one is removed)
  ale.aos8.aos8_lag_interfaces:
    config:
      - agg_id: 41
        members:
          - member: 1/1/7
        type: lacp
        size: 2
        actor_admin_key: 41
        admin_state: disable
        actor_system_id: 00:20:da:81:d5:b0
        partner_system_id: 00:20:da:81:d5:b1
        partner_admin_key: 3
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no linkagg static port 1/1/5
# no linkagg static agg 40
# linkagg lacp agg 41 admin-state disable
# linkagg lacp agg 41 partner admin-key 3

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_lag_interfaces:
    config:
      - agg_id: 10
        members:
          - member: 1/1/1
        type: lacp
        size: 2
        actor_admin_key: 10
    state: rendered

# Value returned as rendered
# --------------------------
# - linkagg lacp agg 10 size 2 actor admin-key 10
# - linkagg lacp port 1/1/1 actor admin-key 10

- name: Convert configuration lines into structured data
  ale.aos8.aos8_lag_interfaces:
    running_config: "linkagg static agg 10 size 4 admin-state enable \nlinkagg static port 1/1/5 agg\
      \ 10\n"
    state: parsed

# Value returned as parsed
# ------------------------
# - agg_id: 10
#   members:
#     - member: 1/1/5
#   type: static
#   size: 4
#   admin_state: enable

- name: Remove a link aggregate
  ale.aos8.aos8_lag_interfaces:
    config:
      - agg_id: 41
    state: deleted

# Commands sent to the switch
# ---------------------------
# no linkagg lacp port 1/1/7
# no linkagg lacp agg 41

- name: Remove every link aggregate
  ale.aos8.aos8_lag_interfaces:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no linkagg static agg 42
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
    - linkagg static agg 40 size 4 hash source-mac
    - linkagg static agg 40 name "to rack 1"
    - linkagg lacp agg 41 size 2 actor admin-key 41 actor system-priority 100
    - linkagg static port 1/1/5 agg 40
    - linkagg static port 1/1/6 agg 40
    - linkagg lacp port 1/1/7 actor admin-key 41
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
    - agg_id: 10
      members:
        - member: 1/1/5
      type: static
      size: 4
      admin_state: enable
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - linkagg lacp agg 10 size 2 actor admin-key 10
    - linkagg lacp port 1/1/1 actor admin-key 10
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.lag_interfaces.lag_interfaces import (
    LagInterfacesArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.lag_interfaces.lag_interfaces import (
    LagInterfaces,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=LagInterfacesArgs.argument_spec,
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

    result = LagInterfaces(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
