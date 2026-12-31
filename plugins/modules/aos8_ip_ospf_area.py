#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_ip_ospf_area
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_ip_ospf_area
short_description: Resource module to configure OSPF areas
description:
  - This module manages OSPF areas on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - AOS8 Ansible Collection (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - In new playbooks, prefer M(ale.aos8.aos8_ospfv2), which has the options of several modules in one.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - OSPF must be loaded in the VRF. M(ale.aos8.aos8_ip_load_ospf) loads it.
  - AOS removes an area even when interfaces are in it. The interfaces keep the area in their configuration.
options:
  config:
    description:
      - A list of OSPF areas.
    type: list
    elements: dict
    suboptions:
      vrf_name:
        description:
          - Name of the VRF. The default VRF is used when it is left out.
        type: str
      default:
        description:
          - Says that the entry is in the default VRF, which is the case when O(config[].vrf_name) is
            left out.
        type: bool
      area_id:
        description:
          - Area, as in V(0.0.0.1). A number, as in V(1), is accepted too.
        type: str
        required: true
      type:
        description:
          - Type of the area. A new area is V(normal). The backbone area is always V(normal).
        type: str
        choices:
          - normal
          - stub
          - nssa
      summary:
        description:
          - Enables or disables the summary routes sent into the area. A new area has it enabled. V(disable)
            is only possible in a V(stub) or V(nssa) area.
        type: str
        choices:
          - enable
          - disable
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot ospf) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) makes each given entry match the task exactly. Attributes that are left out go back
        to their default value.
      - C(overridden) makes the whole resource match the task. Areas found on the switch that are not
        in the task are removed, in every VRF.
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
- name: Create the backbone area and a stub area without summary routes
  ale.aos8.aos8_ip_ospf_area:
    config:
      - area_id: 0.0.0.0
      - area_id: 0.0.0.2
        type: stub
        summary: disable
    state: merged

# Commands sent to the switch
# ---------------------------
# ip ospf area 0.0.0.0
# ip ospf area 0.0.0.2
# ip ospf area 0.0.0.2 type stub
# ip ospf area 0.0.0.2 summary disable

- name: Give existing areas and new ones in the same list, one in a VRF
  ale.aos8.aos8_ip_ospf_area:
    config:
      - area_id: '0'
        default: true
      - area_id: '4'
        type: nssa
      - area_id: 0.0.0.0
        vrf_name: RED
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED ip ospf area 0.0.0.0
# ip ospf area 0.0.0.4
# ip ospf area 0.0.0.4 type nssa

- name: Change the type of an area
  ale.aos8.aos8_ip_ospf_area:
    config:
      - area_id: 0.0.0.4
        type: stub
    state: merged

# Commands sent to the switch
# ---------------------------
# ip ospf area 0.0.0.4 type stub

- name: Read the areas from the switch
  ale.aos8.aos8_ip_ospf_area:
    state: gathered

- name: Give an area without its type (it goes back to the default values)
  ale.aos8.aos8_ip_ospf_area:
    config:
      - area_id: 0.0.0.2
    state: replaced

# Commands sent to the switch
# ---------------------------
# ip ospf area 0.0.0.2 type normal

- name: Keep only two areas (every other area is removed)
  ale.aos8.aos8_ip_ospf_area:
    config:
      - area_id: 0.0.0.0
      - area_id: 0.0.0.4
        type: stub
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no ip ospf area 0.0.0.2
# vrf RED no ip ospf area 0.0.0.0

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_ip_ospf_area:
    config:
      - area_id: '1'
        type: normal
        summary: enable
        vrf_name: BLUE
    state: rendered

# Value returned as rendered
# --------------------------
# - vrf BLUE ip ospf area 0.0.0.1

- name: Convert configuration lines into structured data
  ale.aos8.aos8_ip_ospf_area:
    running_config: "ip ospf area 0.0.0.0\nip ospf area 0.0.0.1\nip ospf area 0.0.0.1 type nssa\nip\
      \ ospf area 0.0.0.1 default-metric 0 \n"
    state: parsed

# Value returned as parsed
# ------------------------
# - area_id: 0.0.0.0
#   type: normal
#   summary: enable
# - area_id: 0.0.0.1
#   type: nssa
#   summary: enable

- name: Remove an area
  ale.aos8.aos8_ip_ospf_area:
    config:
      - area_id: 0.0.0.4
    state: deleted

# Commands sent to the switch
# ---------------------------
# no ip ospf area 0.0.0.4

- name: Remove every area
  ale.aos8.aos8_ip_ospf_area:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no ip ospf area 0.0.0.6
# no ip ospf area 0.0.0.0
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
    - ip ospf area 0.0.0.0
    - ip ospf area 0.0.0.2
    - ip ospf area 0.0.0.2 type stub
    - ip ospf area 0.0.0.2 summary disable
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
    - area_id: 0.0.0.0
      type: normal
      summary: enable
    - area_id: 0.0.0.1
      type: nssa
      summary: enable
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vrf BLUE ip ospf area 0.0.0.1
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_ospf_area.ip_ospf_area import (
    IpOspfAreaArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.ip_ospf_area.ip_ospf_area import (
    IpOspfArea,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IpOspfAreaArgs.argument_spec,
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

    result = IpOspfArea(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
