#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_linkagg_lacp_agg_size
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_linkagg_lacp_agg_size
short_description: Resource module to configure LACP link aggregates
description:
  - This module manages dynamic (LACP) link aggregates on Alcatel-Lucent Enterprise OmniSwitch devices
    running AOS 8.
version_added: 1.2.0
author:
  - Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - In new playbooks, prefer M(ale.aos8.aos8_lag_interfaces), which has the options of several modules
    in one.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - AOS cannot change the size of a link aggregate. The module removes the link aggregate and creates
    it again with all its attributes, and shows a warning. AOS accepts this even when VLANs or router
    ports use the link aggregate.
  - The ports join the link aggregate that has the same administrative key. M(ale.aos8.aos8_linkagg_lacp_port_actor_admin_key)
    manages the ports.
  - Changing the hashing algorithm can interrupt the traffic for a short time.
options:
  config:
    description:
      - A list of LACP link aggregates.
    type: list
    elements: dict
    suboptions:
      agg_id:
        description:
          - Number of the link aggregate.
        type: int
        required: true
      agg_id_range_end:
        description:
          - Last link aggregate of a range that starts with O(config[].agg_id).
        type: int
      size:
        description:
          - Number of ports the link aggregate can have. It is needed to create a link aggregate.
        type: int
      name:
        description:
          - Name of the link aggregate. It can contain spaces.
        type: str
      admin_state:
        description:
          - Enables or disables the link aggregate. A new link aggregate is enabled.
        type: str
        choices:
          - enable
          - disable
      actor_admin_key:
        description:
          - Administrative key, from 1 to 65535. The ports with the same key join this link aggregate.
        type: int
      actor_system_priority:
        description:
          - System priority of this switch for the link aggregate.
        type: int
      actor_system_id:
        description:
          - MAC address used as system ID of this switch for the link aggregate.
        type: str
      partner_system_id:
        description:
          - MAC address of the remote system.
        type: str
      partner_system_priority:
        description:
          - System priority of the remote system.
        type: int
      partner_admin_key:
        description:
          - Administrative key of the remote link aggregate.
        type: int
      multi_chassis_active:
        description:
          - AOS 8 does not support this option. The module fails when it is V(true).
        type: bool
      hash:
        description:
          - Hashing algorithm. The default one is V(source-and-destination-ip).
        type: str
        choices:
          - source-mac
          - destination-mac
          - source-and-destination-mac
          - source-ip
          - destination-ip
          - source-and-destination-ip
          - tunnel-protocol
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
- name: Create LACP link aggregates
  ale.aos8.aos8_linkagg_lacp_agg_size:
    config:
      - agg_id: 40
        size: 2
        actor_admin_key: 40
      - agg_id: 41
        size: 4
        name: core
        admin_state: enable
        actor_admin_key: 41
        actor_system_priority: 7
        actor_system_id: 00:20:da:81:d5:b0
        hash: tunnel-protocol
    state: merged

# Commands sent to the switch
# ---------------------------
# linkagg lacp agg 40 size 2 actor admin-key 40
# linkagg lacp agg 41 size 4 name "core" admin-state enable actor admin-key 41 actor system-priority 7 actor system-id 00:20:da:81:d5:b0 hash tunnel-protocol

- name: Describe the remote system of an LACP link aggregate
  ale.aos8.aos8_linkagg_lacp_agg_size:
    config:
      - agg_id: 41
        partner_system_id: 00:20:da:81:d5:b1
        partner_system_priority: 55
        partner_admin_key: 3
    state: merged

# Commands sent to the switch
# ---------------------------
# linkagg lacp agg 41 partner system-id 00:20:da:81:d5:b1
# linkagg lacp agg 41 partner system-priority 55
# linkagg lacp agg 41 partner admin-key 3

- name: Give an existing link aggregate and a range of new ones in the same list
  ale.aos8.aos8_linkagg_lacp_agg_size:
    config:
      - agg_id: 40
        size: 2
        admin_state: enable
      - agg_id: 42
        agg_id_range_end: 43
        size: 2
        admin_state: disable
        hash: source-mac
    state: merged

# Commands sent to the switch
# ---------------------------
# linkagg lacp agg 42 size 2 admin-state disable hash source-mac
# linkagg lacp agg 43 size 2 admin-state disable hash source-mac

- name: Change attributes of an LACP link aggregate
  ale.aos8.aos8_linkagg_lacp_agg_size:
    config:
      - agg_id: 40
        name: uplink
        actor_admin_key: 140
        hash: destination-ip
        admin_state: disable
    state: merged

# Commands sent to the switch
# ---------------------------
# linkagg lacp agg 40 name "uplink"
# linkagg lacp agg 40 actor admin-key 140
# linkagg lacp agg 40 hash destination-ip
# linkagg lacp agg 40 admin-state disable

- name: Change the size of an LACP link aggregate (it is created again)
  ale.aos8.aos8_linkagg_lacp_agg_size:
    config:
      - agg_id: 40
        size: 8
        hash: source-and-destination-mac
    state: merged

# Commands sent to the switch
# ---------------------------
# no linkagg lacp agg 40
# linkagg lacp agg 40 size 8 name "uplink" admin-state disable actor admin-key 140 hash source-and-destination-mac

- name: Read the LACP link aggregates from the switch
  ale.aos8.aos8_linkagg_lacp_agg_size:
    state: gathered

- name: Make an LACP link aggregate match the task exactly
  ale.aos8.aos8_linkagg_lacp_agg_size:
    config:
      - agg_id: 41
        size: 4
        actor_admin_key: 41
        hash: source-ip
    state: replaced

# Commands sent to the switch
# ---------------------------
# no linkagg lacp agg 41 name
# no linkagg lacp agg 41 actor system-priority
# no linkagg lacp agg 41 actor system-id
# no linkagg lacp agg 41 partner system-id
# no linkagg lacp agg 41 partner system-priority
# no linkagg lacp agg 41 partner admin-key
# linkagg lacp agg 41 hash source-ip

- name: Keep only one LACP link aggregate (every other one is removed)
  ale.aos8.aos8_linkagg_lacp_agg_size:
    config:
      - agg_id: 41
        size: 4
        actor_admin_key: 41
        hash: source-and-destination-ip
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no linkagg lacp agg 40
# no linkagg lacp agg 42
# linkagg lacp agg 41 hash source-and-destination-ip

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_linkagg_lacp_agg_size:
    config:
      - agg_id: 5
        size: 2
        admin_state: enable
    state: rendered

# Value returned as rendered
# --------------------------
# - linkagg lacp agg 5 size 2 admin-state enable

- name: Convert configuration lines into structured data
  ale.aos8.aos8_linkagg_lacp_agg_size:
    running_config: "linkagg lacp agg 4 size 2 hash source-ip admin-state enable \nlinkagg lacp agg\
      \ 4 actor admin-key 4\nlinkagg static agg 5 size 2 admin-state enable \n"
    state: parsed

# Value returned as parsed
# ------------------------
# - agg_id: 4
#   size: 2
#   hash: source-ip
#   admin_state: enable
#   actor_admin_key: 4

- name: Remove an LACP link aggregate
  ale.aos8.aos8_linkagg_lacp_agg_size:
    config:
      - agg_id: 41
    state: deleted

# Commands sent to the switch
# ---------------------------
# no linkagg lacp agg 41

- name: Remove every LACP link aggregate
  ale.aos8.aos8_linkagg_lacp_agg_size:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no linkagg lacp agg 44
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
    - linkagg lacp agg 40 size 2 actor admin-key 40
    - linkagg lacp agg 41 size 4 name "core" admin-state enable actor admin-key 41 actor system-priority
      7 actor system-id 00:20:da:81:d5:b0 hash tunnel-protocol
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
    - agg_id: 4
      size: 2
      hash: source-ip
      admin_state: enable
      actor_admin_key: 4
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - linkagg lacp agg 5 size 2 admin-state enable
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.linkagg_lacp_agg_size.linkagg_lacp_agg_size import (
    LinkaggLacpAggSizeArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.linkagg_lacp_agg_size.linkagg_lacp_agg_size import (
    LinkaggLacpAggSize,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=LinkaggLacpAggSizeArgs.argument_spec,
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

    result = LinkaggLacpAggSize(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
