#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_vlan_members_tagged
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_vlan_members_tagged
short_description: Resource module to configure the tagged members of VLANs
description:
  - This module manages the tagged ports and link aggregates of VLANs on Alcatel-Lucent Enterprise OmniSwitch
    devices running AOS 8.
  - Untagged members are not part of this resource.
version_added: 1.2.0
author:
  - Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The VLANs and the link aggregates must exist.
  - M(ale.aos8.aos8_l2_interfaces) manages the same members. Use only one of the two modules for a given
    VLAN.
options:
  config:
    description:
      - A list of tagged members. Each entry can give a range of VLANs and a range of members.
    type: list
    elements: dict
    suboptions:
      vlan_id:
        description:
          - ID of the VLAN, or first VLAN of a range.
        type: int
        required: true
      vlan_id_range_end:
        description:
          - Last VLAN of the range.
        type: int
      member_type:
        description:
          - Type of the members.
        type: str
        choices:
          - port
          - linkagg
        required: true
      port:
        description:
          - Port, as in C(1/1/1), or first port of a range. Required with O(config[].member_type=port).
        type: str
      port_range_end:
        description:
          - Last port of the range, as in C(8) or C(1/1/8).
        type: str
      agg_id:
        description:
          - Link aggregate, or first one of a range. Required with O(config[].member_type=linkagg).
        type: int
      agg_id_range_end:
        description:
          - Last link aggregate of the range.
        type: int
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot vlan) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) makes the tagged members of each given VLAN match the task exactly. Other tagged
        members of these VLANs are removed.
      - C(overridden) makes the whole resource match the task. Tagged members found on the switch that
        are not in the task are removed, in every VLAN.
      - C(deleted) removes the given members. Without O(config), the tagged members of every VLAN are
        removed.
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
- name: Tag a range of ports and a link aggregate in a range of VLANs
  ale.aos8.aos8_vlan_members_tagged:
    config:
      - vlan_id: 20
        member_type: port
        port: 1/1/5
        vlan_id_range_end: 22
        port_range_end: '7'
      - vlan_id: 20
        member_type: linkagg
        agg_id: 7
    state: merged

# Commands sent to the switch
# ---------------------------
# vlan 20-22 members port 1/1/5-7 tagged
# vlan 20 members linkagg 7 tagged

- name: Replace the tagged members of a VLAN
  ale.aos8.aos8_vlan_members_tagged:
    config:
      - vlan_id: 21
        member_type: port
        port: 1/1/6
      - vlan_id: 21
        member_type: port
        port: 1/1/9
    state: replaced

# Commands sent to the switch
# ---------------------------
# no vlan 21 members port 1/1/5
# no vlan 21 members port 1/1/7
# vlan 21 members port 1/1/9 tagged

- name: Read the tagged members from the switch
  ale.aos8.aos8_vlan_members_tagged:
    state: gathered

- name: Keep only two members (every other tagged member is removed)
  ale.aos8.aos8_vlan_members_tagged:
    config:
      - vlan_id: 10
        member_type: port
        port: 1/1/1
      - vlan_id: 20
        member_type: port
        port: 1/1/5
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no vlan 20 members port 1/1/6-8
# no vlan 20 members linkagg 7

- name: Show the commands for tagged members without connecting to the switch
  ale.aos8.aos8_vlan_members_tagged:
    config:
      - vlan_id: 100
        member_type: port
        port: 1/1/1
        vlan_id_range_end: 110
        port_range_end: '2'
      - vlan_id: 100
        member_type: linkagg
        agg_id: 1
        agg_id_range_end: 2
    state: rendered

# Value returned as rendered
# --------------------------
# - vlan 100-110 members port 1/1/1-2 tagged
# - vlan 100 members linkagg 1 tagged
# - vlan 100 members linkagg 2 tagged

- name: Convert configuration lines into structured data
  ale.aos8.aos8_vlan_members_tagged:
    running_config: |
      vlan 20-22 admin-state enable
      vlan 20 members port 1/1/5-6 tagged
      vlan 20 members port 1/1/9 untagged
      vlan 21 members linkagg 5 tagged
    state: parsed

# Value returned as parsed
# ------------------------
# - vlan_id: 20
#   member_type: port
#   port: 1/1/5
#   port_range_end: '6'
# - vlan_id: 21
#   member_type: linkagg
#   agg_id: 5

- name: Remove a tagged member
  ale.aos8.aos8_vlan_members_tagged:
    config:
      - vlan_id: 20
        member_type: port
        port: 1/1/5
    state: deleted

# Commands sent to the switch
# ---------------------------
# no vlan 20 members port 1/1/5

- name: Remove every tagged member
  ale.aos8.aos8_vlan_members_tagged:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no vlan 10 members port 1/1/1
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
    - vlan 20-22 members port 1/1/5-7 tagged
    - vlan 20 members linkagg 7 tagged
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
    - vlan_id: 20
      member_type: port
      port: 1/1/5
      port_range_end: '6'
    - vlan_id: 21
      member_type: linkagg
      agg_id: 5
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vlan 100-110 members port 1/1/1-2 tagged
    - vlan 100 members linkagg 1 tagged
    - vlan 100 members linkagg 2 tagged
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.vlan_members_tagged.vlan_members_tagged import (
    VlanMembersTaggedArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.vlan_members_tagged.vlan_members_tagged import (
    VlanMembersTagged,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=VlanMembersTaggedArgs.argument_spec,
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

    result = VlanMembersTagged(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
