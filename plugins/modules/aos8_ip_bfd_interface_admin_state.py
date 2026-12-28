#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_ip_bfd_interface_admin_state
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_ip_bfd_interface_admin_state
short_description: Resource module to enable or disable BFD interfaces
description:
  - This module manages the administrative state of BFD interfaces on Alcatel-Lucent Enterprise OmniSwitch
    devices running AOS 8.
version_added: 1.2.0
author:
  - Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - In new playbooks, prefer M(ale.aos8.aos8_bfd_interfaces), which has the options of several modules
    in one.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The BFD interface must exist. M(ale.aos8.aos8_ip_bfd_interface) creates it.
  - AOS removes this setting from its configuration when it has its default value, so C(deleted) sets
    the default value. It is V(disable).
options:
  config:
    description:
      - A list of BFD interfaces.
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
      if_name:
        description:
          - Name of the IP interface. It is case sensitive and can contain spaces.
        type: str
        required: true
      ip_version:
        description:
          - Says if it is an IPv4 or an IPv6 interface.
        type: str
        choices:
          - ip
          - ipv6
        default: ip
      admin_state:
        description:
          - Enables or disables the BFD interface. It is needed, except with O(state=deleted).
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
      - C(replaced) does the same as C(merged).
      - C(overridden) makes the whole resource match the task. The interfaces that are not in the task
        go back to V(disable), in every VRF.
      - C(deleted) puts the given interfaces back to V(disable). Without O(config), this is done for
        every interface, in every VRF.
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
- name: Enable BFD interfaces, IPv4, IPv6 and in a VRF
  ale.aos8.aos8_ip_bfd_interface_admin_state:
    config:
      - if_name: val 31
        ip_version: ip
        admin_state: enable
      - if_name: val v6
        ip_version: ipv6
        admin_state: enable
      - if_name: red33
        ip_version: ip
        admin_state: enable
        vrf_name: RED
    state: merged

# Commands sent to the switch
# ---------------------------
# ip bfd interface "val 31" admin-state enable
# ipv6 bfd interface "val v6" admin-state enable
# vrf RED ip bfd interface "red33" admin-state enable

- name: Read the state of the BFD interfaces from the switch
  ale.aos8.aos8_ip_bfd_interface_admin_state:
    state: gathered

- name: Disable a BFD interface
  ale.aos8.aos8_ip_bfd_interface_admin_state:
    config:
      - if_name: val 31
        ip_version: ip
        admin_state: disable
    state: replaced

# Commands sent to the switch
# ---------------------------
# ip bfd interface "val 31" admin-state disable

- name: Enable one interface and disable every other one
  ale.aos8.aos8_ip_bfd_interface_admin_state:
    config:
      - if_name: val 31
        ip_version: ip
        admin_state: enable
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# ip bfd interface "val32" admin-state disable
# ipv6 bfd interface "val v6" admin-state disable
# vrf RED ip bfd interface "red33" admin-state disable
# ip bfd interface "val 31" admin-state enable

- name: Disable one interface, deleted state
  ale.aos8.aos8_ip_bfd_interface_admin_state:
    config:
      - if_name: val 31
    state: deleted

# Commands sent to the switch
# ---------------------------
# ip bfd interface "val 31" admin-state disable

- name: Disable every BFD interface
  ale.aos8.aos8_ip_bfd_interface_admin_state:
    state: deleted

# Commands sent to the switch
# ---------------------------
# ip bfd interface "val32" admin-state disable
# vrf RED ip bfd interface "red33" admin-state disable

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_ip_bfd_interface_admin_state:
    config:
      - if_name: users
        ip_version: ip
        admin_state: enable
        vrf_name: BLUE
    state: rendered

# Value returned as rendered
# --------------------------
# - vrf BLUE ip bfd interface "users" admin-state enable

- name: Convert configuration lines into structured data
  ale.aos8.aos8_ip_bfd_interface_admin_state:
    running_config: "ip bfd interface \"users\" \nip bfd interface \"users\" admin-state enable\nip\
      \ bfd interface \"guests\" \n"
    state: parsed

# Value returned as parsed
# ------------------------
# - if_name: users
#   ip_version: ip
#   admin_state: enable
# - if_name: guests
#   ip_version: ip
#   admin_state: disable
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
    - ip bfd interface "val 31" admin-state enable
    - ipv6 bfd interface "val v6" admin-state enable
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
    - if_name: users
      ip_version: ip
      admin_state: enable
    - if_name: guests
      ip_version: ip
      admin_state: disable
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vrf BLUE ip bfd interface "users" admin-state enable
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_bfd_interface_admin_state.ip_bfd_interface_admin_state import (
    IpBfdInterfaceAdminStateArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.ip_bfd_interface_admin_state.ip_bfd_interface_admin_state import (
    IpBfdInterfaceAdminState,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IpBfdInterfaceAdminStateArgs.argument_spec,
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

    result = IpBfdInterfaceAdminState(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
