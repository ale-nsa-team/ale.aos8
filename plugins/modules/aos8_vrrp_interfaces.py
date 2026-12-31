#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_vrrp_interfaces
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_vrrp_interfaces
short_description: Resource module to configure the VRRP virtual routers of IP interfaces
description:
  - This module manages the IPv4 virtual routers of VRRP on Alcatel-Lucent Enterprise OmniSwitch devices
    running AOS 8. Each entry is an IP interface, with its virtual routers.
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - AOS changes a virtual router only while it is disabled. The module disables it, makes the change
    and enables it again. Another switch can become the master during the change.
  - The IP interface must exist, see M(ale.aos8.aos8_l3_interfaces). AOS removes the virtual routers
    of an interface that is removed.
  - AOS loads VRRP in the default VRF, and in the VRFs created with the C(max) profile. The module loads
    it in the VRFs with the C(low) profile, and refuses the ones created with O(ale.aos8.aos8_vrf#module:config[].no_autoload_vrrp=true).
  - IPv6 virtual routers, VRRP groups, tracking policies and the default values of the switch are not
    managed.
options:
  config:
    description:
      - A list of IP interfaces with their virtual routers.
    type: list
    elements: dict
    suboptions:
      name:
        description:
          - Name of the IP interface. It is case sensitive and can contain spaces.
        type: str
        required: true
      vrf:
        description:
          - Name of the VRF. The default VRF is used when it is left out.
        type: str
      virtual_routers:
        description:
          - The virtual routers of the interface.
          - With O(state=deleted), only the given virtual routers are removed. Every virtual router
            of the interface is removed when the list is left out.
        type: list
        elements: dict
        suboptions:
          vrid:
            description:
              - Identifier of the virtual router, from 1 to 255. It can only be on one interface of
                a VRF.
            type: int
            required: true
          addresses:
            description:
              - Virtual IPv4 addresses, without a mask. A virtual router needs one address before it
                is enabled.
              - With O(state=merged), the addresses are added to the ones of the switch.
            type: list
            elements: str
          priority:
            description:
              - Priority to become the master, from 1 to 255. The highest one wins. The default value
                is 100.
              - 255 is only for the switch that has the virtual address on its own interface. AOS gives
                it 255 when the virtual router is enabled, whatever the task says.
            type: int
          version:
            description:
              - Version of VRRP. It must be the same on every switch of the virtual router. The default
                value is 2.
            type: int
            choices:
              - 2
              - 3
          interval:
            description:
              - Time between two advertisements, in hundredths of a second. The default value is 100.
                With version 2, it is a multiple of 100, from 100 to 25500. With version 3, it is a
                multiple of 10, from 10 to 4090. It goes back to 100 when the version changes and the
                interval is left out.
            type: int
          preempt:
            description:
              - Lets a switch with a higher priority take the place of the master. The default value
                is V(true).
            type: bool
          accept:
            description:
              - Lets the master answer to packets for the virtual address when it does not have this
                address on its own interface, as a ping. It exists with version 3 only. The default
                value is V(true).
            type: bool
          admin_state:
            description:
              - Administrative state of the virtual router. The default value is V(disable).
            type: str
            choices:
              - enable
              - disable
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot vrrp) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) makes each given interface match the task exactly. Virtual routers and addresses
        that are not in the task are removed, and options that are left out go back to their default
        value, except O(config[].virtual_routers[].admin_state), which does not change.
      - C(overridden) does the same, and removes the virtual routers from the interfaces that are not
        in the task, in every VRF.
      - C(deleted) removes the given virtual routers, or every virtual router of an interface that is
        given alone. Without O(config), every IPv4 virtual router is removed.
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
- name: Join the gateway of the users as a backup, and create the one of another VRF
  ale.aos8.aos8_vrrp_interfaces:
    config:
      - name: val 31
        virtual_routers:
          - vrid: 11
            addresses:
              - 10.31.0.254
            priority: 90
            version: 2
            admin_state: enable
      - name: red33
        vrf: RED
        virtual_routers:
          - vrid: 21
            addresses:
              - 10.33.0.254
            version: 3
            interval: 50
            accept: true
            admin_state: enable
    state: merged

# Commands sent to the switch
# ---------------------------
# ip vrrp 11 interface "val 31"
# ip vrrp 11 interface "val 31" version v2
# ip vrrp 11 interface "val 31" priority 90
# ip vrrp 11 interface "val 31" address 10.31.0.254
# ip vrrp 11 interface "val 31" admin-state enable
# vrf RED ip vrrp 21 interface "red33"
# vrf RED ip vrrp 21 interface "red33" version v3
# vrf RED ip vrrp 21 interface "red33" interval 50 accept
# vrf RED ip vrrp 21 interface "red33" address 10.33.0.254
# vrf RED ip vrrp 21 interface "red33" admin-state enable

- name: Take over the gateway (the virtual router is disabled during the change)
  ale.aos8.aos8_vrrp_interfaces:
    config:
      - name: val 31
        virtual_routers:
          - vrid: 11
            priority: 140
    state: merged

# Commands sent to the switch
# ---------------------------
# ip vrrp 11 interface "val 31" admin-state disable
# ip vrrp 11 interface "val 31" priority 140
# ip vrrp 11 interface "val 31" admin-state enable

- name: Add a virtual address, and another virtual router with version 3
  ale.aos8.aos8_vrrp_interfaces:
    config:
      - name: val 31
        virtual_routers:
          - vrid: 11
            addresses:
              - 10.31.0.253
          - vrid: 12
            addresses:
              - 10.31.0.252
            version: 3
            interval: 10
            preempt: false
            accept: false
            admin_state: disable
    state: merged

# Commands sent to the switch
# ---------------------------
# ip vrrp 11 interface "val 31" admin-state disable
# ip vrrp 11 interface "val 31" address 10.31.0.253
# ip vrrp 11 interface "val 31" admin-state enable
# ip vrrp 12 interface "val 31"
# ip vrrp 12 interface "val 31" version v3
# ip vrrp 12 interface "val 31" interval 10 no preempt no accept
# ip vrrp 12 interface "val 31" address 10.31.0.252

- name: Read the virtual routers from the switch
  ale.aos8.aos8_vrrp_interfaces:
    state: gathered

- name: Change the version (the interval goes back to its default value)
  ale.aos8.aos8_vrrp_interfaces:
    config:
      - name: val 31
        virtual_routers:
          - vrid: 12
            version: 2
    state: merged

# Commands sent to the switch
# ---------------------------
# ip vrrp 12 interface "val 31" version v2
# ip vrrp 12 interface "val 31" interval 100

- name: Make an interface match the task exactly (the other virtual router and the other address are
    removed)
  ale.aos8.aos8_vrrp_interfaces:
    config:
      - name: val 31
        virtual_routers:
          - vrid: 11
            addresses:
              - 10.31.0.253
            interval: 200
    state: replaced

# Commands sent to the switch
# ---------------------------
# no ip vrrp 12 interface "val 31"
# ip vrrp 11 interface "val 31" admin-state disable
# ip vrrp 11 interface "val 31" interval 200 priority 100
# ip vrrp 11 interface "val 31" no address 10.31.0.254
# ip vrrp 11 interface "val 31" admin-state enable

- name: Keep only one virtual router (every other one is removed, in every VRF)
  ale.aos8.aos8_vrrp_interfaces:
    config:
      - name: val 31
        virtual_routers:
          - vrid: 11
            addresses:
              - 10.31.0.254
            priority: 110
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no ip vrrp 13 interface "val32"
# vrf RED no ip vrrp 21 interface "red33"
# vrf LOWV no ip vrrp 31 interface "low34"
# ip vrrp 11 interface "val 31" interval 100 priority 110
# ip vrrp 11 interface "val 31" no address 10.31.0.253

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_vrrp_interfaces:
    config:
      - name: users
        vrf: BLUE
        virtual_routers:
          - vrid: 5
            addresses:
              - 10.5.0.1
            version: 3
            interval: 50
            accept: true
            admin_state: enable
    state: rendered

# Value returned as rendered
# --------------------------
# - vrf BLUE ip vrrp 5 interface "users"
# - vrf BLUE ip vrrp 5 interface "users" version v3
# - vrf BLUE ip vrrp 5 interface "users" interval 50 accept
# - vrf BLUE ip vrrp 5 interface "users" address 10.5.0.1
# - vrf BLUE ip vrrp 5 interface "users" admin-state enable

- name: Convert configuration lines into structured data
  ale.aos8.aos8_vrrp_interfaces:
    running_config: |
      ip vrrp 11 interface "t20" priority 90 preempt interval 100 version v2
      ip vrrp 11 interface "t20" address 10.20.0.1
      ip vrrp 11 interface "t20" admin-state enable
    state: parsed

# Value returned as parsed
# ------------------------
# - name: t20
#   virtual_routers:
#     - vrid: 11
#       addresses:
#         - 10.20.0.1
#       priority: 90
#       version: 2
#       interval: 100
#       preempt: true
#       admin_state: enable

- name: Remove one virtual router
  ale.aos8.aos8_vrrp_interfaces:
    config:
      - name: val 31
        virtual_routers:
          - vrid: 12
    state: deleted

# Commands sent to the switch
# ---------------------------
# no ip vrrp 12 interface "val 31"

- name: Remove every virtual router of an interface
  ale.aos8.aos8_vrrp_interfaces:
    config:
      - name: val 31
    state: deleted

# Commands sent to the switch
# ---------------------------
# no ip vrrp 11 interface "val 31"

- name: Remove every virtual router of the switch
  ale.aos8.aos8_vrrp_interfaces:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no ip vrrp 13 interface "val32"
# vrf RED no ip vrrp 21 interface "red33"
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
    - ip vrrp 11 interface "val 31"
    - ip vrrp 11 interface "val 31" version v2
    - ip vrrp 11 interface "val 31" priority 90
    - ip vrrp 11 interface "val 31" address 10.31.0.254
    - ip vrrp 11 interface "val 31" admin-state enable
    - vrf RED ip vrrp 21 interface "red33"
    - vrf RED ip vrrp 21 interface "red33" version v3
    - vrf RED ip vrrp 21 interface "red33" interval 50 accept
    - vrf RED ip vrrp 21 interface "red33" address 10.33.0.254
    - vrf RED ip vrrp 21 interface "red33" admin-state enable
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
    - name: t20
      virtual_routers:
        - vrid: 11
          addresses:
            - 10.20.0.1
          priority: 90
          version: 2
          interval: 100
          preempt: true
          admin_state: enable
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vrf BLUE ip vrrp 5 interface "users"
    - vrf BLUE ip vrrp 5 interface "users" version v3
    - vrf BLUE ip vrrp 5 interface "users" interval 50 accept
    - vrf BLUE ip vrrp 5 interface "users" address 10.5.0.1
    - vrf BLUE ip vrrp 5 interface "users" admin-state enable
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.vrrp_interfaces.vrrp_interfaces import (
    VrrpInterfacesArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.vrrp_interfaces.vrrp_interfaces import (
    VrrpInterfaces,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=VrrpInterfacesArgs.argument_spec,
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

    result = VrrpInterfaces(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
