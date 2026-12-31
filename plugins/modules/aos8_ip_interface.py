#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_ip_interface
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_ip_interface
short_description: Resource module to configure IP interfaces
description:
  - This module manages the IP interfaces of Alcatel-Lucent Enterprise OmniSwitch devices running AOS
    8, in the default VRF and in the other VRF instances.
  - An interface is bound to a VLAN or to a service. C(Loopback0) is bound to neither.
version_added: 1.2.0
author:
  - Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - AOS cannot change the address of C(Loopback0). The module removes the interface and creates it again.
  - The management interfaces (O(config[].interface_type=emp), O(config[].interface_type=master_emp)
    and O(config[].interface_type=local_chassis)) are never removed by this module.
  - When AOS refuses the address of a new interface, it keeps the interface without an address.
  - O(config[].vip_address), O(config[].mapped_cvlan) and the management interfaces could not be tested
    on a virtual switch.
  - An interface name is unique on the switch, whatever the VRF.
options:
  config:
    description:
      - A list of IP interfaces.
    type: list
    elements: dict
    suboptions:
      vrf_name:
        description:
          - Name of the VRF of the interface. The default VRF is used when it is left out.
        type: str
      default:
        description:
          - Says that the interface is in the default VRF, which is the case when O(config[].vrf_name)
            is left out.
        type: bool
      if_name:
        description:
          - Name of the interface. It is case sensitive and can contain spaces.
        type: str
        required: true
      interface_type:
        description:
          - Type of the interface.
          - V(emp), V(master_emp) and V(local_chassis) are the management interfaces of the switch.
        type: str
        choices:
          - standard
          - emp
          - master_emp
          - local_chassis
        default: standard
      chassis_id:
        description:
          - Chassis of the management interface. Required with O(config[].interface_type=local_chassis).
        type: str
      address:
        description:
          - IPv4 address of the interface. A prefix length can be added, as in C(10.0.0.1/24), in place
            of O(config[].mask).
        type: str
      vip_address:
        description:
          - Virtual IP address of the interface. Mutually exclusive with O(config[].address).
        type: str
      mask:
        description:
          - Subnet mask of the interface.
        type: str
      admin_state:
        description:
          - Administrative state of the interface. A new interface is created enabled.
        type: str
        choices:
          - enable
          - disable
      vlan:
        description:
          - VLAN of the interface. Mutually exclusive with O(config[].service).
        type: int
      service:
        description:
          - Service of the interface. Mutually exclusive with O(config[].vlan).
        type: int
      mapped_cvlan:
        description:
          - Customer VLAN mapped to the VLAN of the interface. Only some OmniSwitch models support it.
        type: int
      forward:
        description:
          - Forwards IP packets to other subnets. The switch does it by default.
        type: bool
      local_proxy_arp:
        description:
          - Enables local proxy ARP. It is disabled by default.
        type: bool
      encapsulation:
        description:
          - Encapsulation of the interface. The default is V(eth2).
        type: str
        choices:
          - eth2
          - snap
      primary:
        description:
          - Makes the interface the primary one of its VLAN.
        type: bool
      ifindex:
        description:
          - Index of the interface. This value is read from the switch and returned by the module. It
            is ignored when given in a task.
        type: int
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot ip) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) makes each given entry match the task exactly. Attributes that are left out go back
        to their default value.
      - C(overridden) makes the whole resource match the task. Interfaces found on the switch that are
        not in the task are removed, in every VRF, except the management interfaces.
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
- name: Create Loopback0, an interface on a VLAN and an interface in a VRF
  ale.aos8.aos8_ip_interface:
    config:
      - if_name: Loopback0
        address: 10.255.0.1
      - if_name: if30
        address: 10.10.30.1
        mask: 255.255.255.0
        vlan: 30
      - if_name: if31
        vrf_name: RED
        address: 10.10.31.1
        mask: 255.255.255.0
        vlan: 31
    state: merged

# Commands sent to the switch
# ---------------------------
# ip interface "Loopback0" address 10.255.0.1
# ip interface "if30" address 10.10.30.1 mask 255.255.255.0 vlan 30
# vrf RED ip interface "if31" address 10.10.31.1 mask 255.255.255.0 vlan 31

- name: Change the address of an interface
  ale.aos8.aos8_ip_interface:
    config:
      - if_name: if30
        address: 10.10.30.2
    state: merged

# Commands sent to the switch
# ---------------------------
# ip interface "if30" address 10.10.30.2 mask 255.255.255.0

- name: Change every option of an interface
  ale.aos8.aos8_ip_interface:
    config:
      - if_name: if30
        admin_state: disable
        forward: false
        local_proxy_arp: true
        encapsulation: snap
        primary: true
    state: merged

# Commands sent to the switch
# ---------------------------
# ip interface "if30" admin-state disable no forward local-proxy-arp primary snap

- name: Replace an interface (the options go back to their default value)
  ale.aos8.aos8_ip_interface:
    config:
      - if_name: if30
        address: 10.10.30.2
        mask: 255.255.255.0
        vlan: 30
    state: replaced

# Commands sent to the switch
# ---------------------------
# ip interface "if30" admin-state enable forward no local-proxy-arp no primary eth2

- name: Change the address of Loopback0
  ale.aos8.aos8_ip_interface:
    config:
      - if_name: Loopback0
        address: 10.255.0.2
    state: merged

# Commands sent to the switch
# ---------------------------
# no ip interface "Loopback0"
# ip interface "Loopback0" address 10.255.0.2

- name: Read the IP interfaces from the switch
  ale.aos8.aos8_ip_interface:
    state: gathered

- name: Keep only int_10, if30 and Loopback0 (every other interface is removed)
  ale.aos8.aos8_ip_interface:
    config:
      - if_name: int_10
        address: 10.10.10.1
        mask: 255.255.255.0
        vlan: 10
      - if_name: if30
        address: 10.10.30.2
        mask: 255.255.255.0
        vlan: 30
      - if_name: Loopback0
        address: 10.255.0.2
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# vrf RED no ip interface "if31"

- name: Create an interface on a service
  ale.aos8.aos8_ip_interface:
    config:
      - if_name: irb100
        address: 10.10.100.1
        mask: 255.255.255.0
        service: 100
    state: merged

# Commands sent to the switch
# ---------------------------
# ip interface "irb100" address 10.10.100.1 mask 255.255.255.0 service 100

- name: Show the commands for the management interfaces without connecting to the switch
  ale.aos8.aos8_ip_interface:
    config:
      - if_name: emp
        interface_type: emp
        address: 192.168.1.10
        mask: 255.255.255.0
      - if_name: master emp
        interface_type: master_emp
        address: 192.168.1.11
        mask: 255.255.255.0
      - if_name: local
        interface_type: local_chassis
        chassis_id: '1'
        address: 192.168.1.12
        mask: 255.255.255.0
    state: rendered

# Value returned as rendered
# --------------------------
# - ip interface emp address 192.168.1.10 mask 255.255.255.0
# - ip interface master emp address 192.168.1.11 mask 255.255.255.0
# - ip interface local chassis-id 1 address 192.168.1.12 mask 255.255.255.0

- name: Show the commands for the options of some models without connecting to the switch
  ale.aos8.aos8_ip_interface:
    config:
      - if_name: vip50
        vip_address: 10.50.0.1
        mask: 255.255.255.0
        vlan: 50
      - if_name: if51
        address: 10.51.0.1
        mask: 255.255.255.0
        vlan: 51
        mapped_cvlan: 100
    state: rendered

# Value returned as rendered
# --------------------------
# - ip interface "vip50" vip-address 10.50.0.1 mask 255.255.255.0 vlan 50
# - ip interface "if51" address 10.51.0.1 mask 255.255.255.0 vlan 51 mapped-cvlan 100

- name: Convert configuration lines into structured data
  ale.aos8.aos8_ip_interface:
    running_config: |
      ip interface "Loopback0" address 1.1.1.10
      ip interface "users" address 10.20.0.1 mask 255.255.255.0 admin-state disable vlan 20 no forward ifindex 1
      vrf RED ip interface "red22" address 10.22.0.1 mask 255.255.255.0 vlan 22 ifindex 2
    state: parsed

# Value returned as parsed
# ------------------------
# - interface_type: standard
#   if_name: Loopback0
#   address: 1.1.1.10
# - interface_type: standard
#   if_name: users
#   address: 10.20.0.1
#   mask: 255.255.255.0
#   admin_state: disable
#   vlan: 20
#   ifindex: 1
#   forward: false
# - interface_type: standard
#   if_name: red22
#   vrf_name: RED
#   address: 10.22.0.1
#   mask: 255.255.255.0
#   vlan: 22
#   ifindex: 2

- name: Remove an interface
  ale.aos8.aos8_ip_interface:
    config:
      - if_name: if30
    state: deleted

# Commands sent to the switch
# ---------------------------
# no ip interface "if30"

- name: Remove every IP interface except the management interfaces
  ale.aos8.aos8_ip_interface:
    state: deleted

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no ip interface "Loopback0"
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
    - ip interface "Loopback0" address 10.255.0.1
    - ip interface "if30" address 10.10.30.1 mask 255.255.255.0 vlan 30
    - vrf RED ip interface "if31" address 10.10.31.1 mask 255.255.255.0 vlan 31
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
    - interface_type: standard
      if_name: Loopback0
      address: 1.1.1.10
    - interface_type: standard
      if_name: users
      address: 10.20.0.1
      mask: 255.255.255.0
      admin_state: disable
      vlan: 20
      ifindex: 1
      forward: false
    - interface_type: standard
      if_name: red22
      vrf_name: RED
      address: 10.22.0.1
      mask: 255.255.255.0
      vlan: 22
      ifindex: 2
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - ip interface emp address 192.168.1.10 mask 255.255.255.0
    - ip interface master emp address 192.168.1.11 mask 255.255.255.0
    - ip interface local chassis-id 1 address 192.168.1.12 mask 255.255.255.0
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_interface.ip_interface import (
    IpInterfaceArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.ip_interface.ip_interface import (
    IpInterface,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IpInterfaceArgs.argument_spec,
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

    result = IpInterface(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
