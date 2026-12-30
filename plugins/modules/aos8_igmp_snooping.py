#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_igmp_snooping
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_igmp_snooping
short_description: Resource module to configure IGMP snooping
description:
  - This module manages IGMP snooping, C(ip multicast) in AOS, for the switch and for its VLANs, on
    Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - A setting of a VLAN is used instead of the setting of the switch, also when it is V(false). A VLAN
    without a setting has the one of the switch.
  - The VLAN must exist. AOS removes its settings with it.
  - It manages the VLANs only. M(ale.aos8.aos8_service_igmp_mld_proxy) manages the IGMP proxy of a service.
  - AOS has the times to answer in tenths of a second. The module returns a value that is not a whole
    number of seconds rounded down.
options:
  config:
    description:
      - The configuration of IGMP snooping.
    type: dict
    suboptions:
      snooping:
        description:
          - IGMP snooping on the switch. The default value is V(false).
        type: bool
      vlans:
        description:
          - The settings of VLANs.
        type: list
        elements: dict
        suboptions:
          vlan_id:
            description:
              - ID of the VLAN.
            type: int
            required: true
          snooping:
            description:
              - IGMP snooping on the VLAN.
            type: bool
          version:
            description:
              - IGMP version. AOS uses V(2) by default.
            type: int
            choices:
              - 1
              - 2
              - 3
          querier:
            description:
              - Sends IGMP queries. AOS does not send them by default.
            type: bool
          fast_leave:
            description:
              - Removes a group from a port as soon as a receiver leaves it, C(zapping) in AOS.
            type: bool
          proxy:
            description:
              - Answers the queries for the receivers, C(proxying) in AOS.
            type: bool
          query_interval:
            description:
              - Time between two queries, in seconds, from 1 to 65535. AOS uses V(125) by default.
            type: int
          query_max_response_time:
            description:
              - Time to answer a query, in seconds, from 1 to 6553. AOS uses V(10) by default.
            type: int
          last_member_query_interval:
            description:
              - Time to answer the query that follows a leave message, in seconds, from 1 to 6553. AOS
                uses V(1) by default.
            type: int
          robustness_variable:
            description:
              - Number of times that a message is sent to compensate for losses, from 1 to 7. AOS uses
                V(2) by default.
            type: int
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot ipms) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) makes each given VLAN match the task exactly. Its settings that are left out are
        removed.
      - C(overridden) does the same, and removes the settings of the switch and of the VLANs that are
        not in the task.
      - C(deleted) removes the settings of the given VLANs, and the one of the switch when O(config.snooping)
        is given. Without O(config), every setting is removed.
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
- name: Enable IGMP snooping, with a querier in one VLAN and not in another VLAN
  ale.aos8.aos8_igmp_snooping:
    config:
      snooping: true
      vlans:
        - vlan_id: 31
          querier: true
        - vlan_id: 32
          snooping: false
    state: merged

# Commands sent to the switch
# ---------------------------
# ip multicast admin-state enable
# ip multicast vlan 31 querying enable
# ip multicast vlan 32 admin-state disable

- name: Give every setting to a VLAN
  ale.aos8.aos8_igmp_snooping:
    config:
      vlans:
        - vlan_id: 31
          snooping: true
          version: 3
          querier: true
          fast_leave: true
          proxy: true
          query_interval: 60
          query_max_response_time: 5
          last_member_query_interval: 2
          robustness_variable: 3
    state: merged

# Commands sent to the switch
# ---------------------------
# ip multicast vlan 31 admin-state enable
# ip multicast vlan 31 version 3
# ip multicast vlan 31 zapping enable
# ip multicast vlan 31 proxying enable
# ip multicast vlan 31 query-interval 60
# ip multicast vlan 31 query-response-interval 50
# ip multicast vlan 31 last-member-query-interval 20
# ip multicast vlan 31 robustness 3

- name: Read the configuration from the switch
  ale.aos8.aos8_igmp_snooping:
    state: gathered

- name: Make a VLAN match the task exactly
  ale.aos8.aos8_igmp_snooping:
    config:
      vlans:
        - vlan_id: 31
          version: 2
          querier: false
          fast_leave: false
          proxy: false
    state: replaced

# Commands sent to the switch
# ---------------------------
# no ip multicast vlan 31 admin-state
# ip multicast vlan 31 version 2
# ip multicast vlan 31 querying disable
# ip multicast vlan 31 zapping disable
# ip multicast vlan 31 proxying disable
# no ip multicast vlan 31 query-interval
# no ip multicast vlan 31 query-response-interval
# no ip multicast vlan 31 last-member-query-interval
# no ip multicast vlan 31 robustness

- name: Keep only this configuration
  ale.aos8.aos8_igmp_snooping:
    config:
      vlans:
        - vlan_id: 32
          version: 1
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no ip multicast admin-state
# no ip multicast vlan 31 version
# no ip multicast vlan 32 admin-state
# ip multicast vlan 32 version 1

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_igmp_snooping:
    config:
      snooping: true
      vlans:
        - vlan_id: 10
          querier: true
          query_max_response_time: 4
    state: rendered

# Value returned as rendered
# --------------------------
# - ip multicast admin-state enable
# - ip multicast vlan 10 querying enable
# - ip multicast vlan 10 query-response-interval 40

- name: Convert configuration lines into structured data
  ale.aos8.aos8_igmp_snooping:
    running_config: |
      ip multicast admin-state enable
      ip multicast vlan 10 querying enable
    state: parsed

# Value returned as parsed
# ------------------------
# snooping: true
# vlans:
#   - vlan_id: 10
#     querier: true

- name: Remove the settings of a VLAN
  ale.aos8.aos8_igmp_snooping:
    config:
      vlans:
        - vlan_id: 32
    state: deleted

# Commands sent to the switch
# ---------------------------
# no ip multicast vlan 32 version

- name: Remove every setting
  ale.aos8.aos8_igmp_snooping:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no ip multicast vlan 31 admin-state
# no ip multicast admin-state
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
    - ip multicast admin-state enable
    - ip multicast vlan 31 querying enable
    - ip multicast vlan 32 admin-state disable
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
    snooping: true
    vlans:
      - vlan_id: 10
        querier: true
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - ip multicast admin-state enable
    - ip multicast vlan 10 querying enable
    - ip multicast vlan 10 query-response-interval 40
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.igmp_snooping.igmp_snooping import (
    IgmpSnoopingArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.igmp_snooping.igmp_snooping import (
    IgmpSnooping,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IgmpSnoopingArgs.argument_spec,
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

    result = IgmpSnooping(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
