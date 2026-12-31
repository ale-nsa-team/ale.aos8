#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_ip_ospf_interface_area
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_ip_ospf_interface_area
short_description: Resource module to configure the area of OSPF interfaces
description:
  - This module manages the area of OSPF interfaces on Alcatel-Lucent Enterprise OmniSwitch devices
    running AOS 8.
version_added: 1.2.0
author:
  - Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - In new playbooks, prefer M(ale.aos8.aos8_ospf_interfaces), which has the options of several modules
    in one.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The OSPF interface must exist. M(ale.aos8.aos8_ip_ospf_interface) creates it.
  - The area should exist. AOS accepts an area that does not exist and answers with a warning, which
    the module shows. M(ale.aos8.aos8_ip_ospf_area) creates areas.
  - An OSPF interface has no default area, and AOS removes the area only with the interface. To remove
    it, the module removes the OSPF interface and creates it again with its other settings. The interface
    loses its OSPF neighbors.
options:
  config:
    description:
      - A list of OSPF interfaces.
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
      interface_name:
        description:
          - Name of the IP interface. It is case sensitive and can contain spaces.
        type: str
        required: true
      area_id:
        description:
          - Area of the OSPF interface, as in V(0.0.0.1). A number, as in V(1), is accepted too. It
            is needed, except with O(state=deleted).
        type: str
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
      - C(replaced) does the same as C(merged).
      - C(overridden) makes the whole resource match the task. The interfaces that are not in the task
        lose their area, in every VRF.
      - C(deleted) removes the area of the given interfaces, and keeps their other settings. Without
        O(config), this is done for every interface, in every VRF.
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
- name: Set the area of two interfaces
  ale.aos8.aos8_ip_ospf_interface_area:
    config:
      - interface_name: val 31
        area_id: 0.0.0.0
      - interface_name: red33
        area_id: 0.0.0.0
        vrf_name: RED
    state: merged

# Commands sent to the switch
# ---------------------------
# ip ospf interface "val 31" area 0.0.0.0
# vrf RED ip ospf interface "red33" area 0.0.0.0

- name: Move an interface to another area, given as a number
  ale.aos8.aos8_ip_ospf_interface_area:
    config:
      - interface_name: red33
        vrf_name: RED
        area_id: '9'
    state: replaced

# Commands sent to the switch
# ---------------------------
# vrf RED ip ospf interface "red33" area 0.0.0.9

- name: Read the area from the switch
  ale.aos8.aos8_ip_ospf_interface_area:
    state: gathered

- name: Remove the area of an interface (its other settings are kept)
  ale.aos8.aos8_ip_ospf_interface_area:
    config:
      - interface_name: val 31
    state: deleted

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no ip ospf interface "val 31"
# ip ospf interface "val 31"
# ip ospf interface "val 31" type point-to-point
# ip ospf interface "val 31" cost 7
# ip ospf interface "val 31" admin-state enable

- name: Keep the area of one interface (the others lose it)
  ale.aos8.aos8_ip_ospf_interface_area:
    config:
      - interface_name: val32
        area_id: 0.0.0.7
    state: overridden

# Commands sent to the switch
# ---------------------------
# vrf RED no ip ospf interface "red33"
# vrf RED ip ospf interface "red33"

- name: Remove the area of every interface
  ale.aos8.aos8_ip_ospf_interface_area:
    state: deleted

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no ip ospf interface "val32"
# ip ospf interface "val32"
# vrf RED no ip ospf interface "red33"
# vrf RED ip ospf interface "red33"

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_ip_ospf_interface_area:
    config:
      - interface_name: users
        area_id: 0.0.0.7
        vrf_name: BLUE
    state: rendered

# Value returned as rendered
# --------------------------
# - vrf BLUE ip ospf interface "users" area 0.0.0.7

- name: Convert configuration lines into structured data
  ale.aos8.aos8_ip_ospf_interface_area:
    running_config: |
      ip ospf interface "users"
      ip ospf interface "users" area 0.0.0.0
    state: parsed

# Value returned as parsed
# ------------------------
# - interface_name: users
#   area_id: 0.0.0.0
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
    - ip ospf interface "val 31" area 0.0.0.0
    - vrf RED ip ospf interface "red33" area 0.0.0.0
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
    - interface_name: users
      area_id: 0.0.0.0
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vrf BLUE ip ospf interface "users" area 0.0.0.7
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_ospf_interface_area.ip_ospf_interface_area import (
    IpOspfInterfaceAreaArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.ip_ospf_interface_area.ip_ospf_interface_area import (
    IpOspfInterfaceArea,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IpOspfInterfaceAreaArgs.argument_spec,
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

    result = IpOspfInterfaceArea(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
