#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_ip_interface_rtr_port
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_ip_interface_rtr_port
short_description: Resource module to configure router ports
description:
  - This module manages router ports on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.
    A router port is an IP interface bound to one port or link aggregate, through a VLAN that nothing
    else uses.
  - Only the IP interfaces bound to a router port are part of this resource.
version_added: 1.2.0
author:
  - Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - In new playbooks, prefer M(ale.aos8.aos8_l3_interfaces), which has the options of several modules
    in one.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The VLAN of a router port must not exist on the switch. AOS manages it with the router port.
  - AOS cannot change the VLAN, the port or the tagging of a router port. The module removes the IP
    interface and creates it again.
  - O(config[].vlan), O(config[].tag_mode) and either O(config[].port) or O(config[].linkagg) are needed,
    except with O(state=deleted).
options:
  config:
    description:
      - A list of router ports.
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
      address:
        description:
          - IPv4 address of the interface. A prefix length can be added, as in C(10.0.0.1/24), in place
            of O(config[].mask).
        type: str
      mask:
        description:
          - Subnet mask of the interface.
        type: str
      vlan:
        description:
          - VLAN used by the router port.
        type: int
      port_type:
        description:
          - Type of the router port. It follows from O(config[].port) or O(config[].linkagg) when it
            is left out.
        type: str
        choices:
          - port
          - linkagg
      port:
        description:
          - Port, as in C(1/1/1). Mutually exclusive with O(config[].linkagg).
        type: str
      linkagg:
        description:
          - Link aggregate. Mutually exclusive with O(config[].port).
        type: int
      tag_mode:
        description:
          - Says if the traffic is tagged with the VLAN.
        type: str
        choices:
          - tagged
          - untagged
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
      - C(overridden) makes the whole resource match the task. Router ports found on the switch that
        are not in the task are removed, in every VRF. Other IP interfaces are left alone.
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
- name: Create router ports on a port, on a link aggregate and in a VRF
  ale.aos8.aos8_ip_interface_rtr_port:
    config:
      - if_name: rp100
        vlan: 4080
        address: 10.40.0.1
        mask: 255.255.255.0
        port: 1/1/5
        tag_mode: untagged
      - if_name: rp101
        vlan: 4081
        address: 10.41.0.1
        mask: 255.255.255.0
        linkagg: 7
        tag_mode: tagged
      - if_name: rp102
        vlan: 4082
        vrf_name: RED
        address: 10.42.0.1
        mask: 255.255.255.0
        port: 1/1/6
        tag_mode: untagged
    state: merged

# Commands sent to the switch
# ---------------------------
# ip interface "rp100" address 10.40.0.1 mask 255.255.255.0 vlan 4080 rtr-port port 1/1/5 untagged
# ip interface "rp101" address 10.41.0.1 mask 255.255.255.0 vlan 4081 rtr-port linkagg 7 tagged
# vrf RED ip interface "rp102" address 10.42.0.1 mask 255.255.255.0 vlan 4082 rtr-port port 1/1/6 untagged

- name: Change the address of a router port
  ale.aos8.aos8_ip_interface_rtr_port:
    config:
      - if_name: rp100
        vlan: 4080
        address: 10.40.0.2
        mask: 255.255.255.0
        port: 1/1/5
        tag_mode: untagged
    state: merged

# Commands sent to the switch
# ---------------------------
# ip interface "rp100" address 10.40.0.2 mask 255.255.255.0

- name: Move a router port to another port (the interface is created again)
  ale.aos8.aos8_ip_interface_rtr_port:
    config:
      - if_name: rp100
        vlan: 4080
        address: 10.40.0.2
        mask: 255.255.255.0
        port: 1/1/8
        tag_mode: tagged
    state: replaced

# Commands sent to the switch
# ---------------------------
# no ip interface "rp100"
# ip interface "rp100" address 10.40.0.2 mask 255.255.255.0 vlan 4080 rtr-port port 1/1/8 tagged

- name: Read the router ports from the switch
  ale.aos8.aos8_ip_interface_rtr_port:
    state: gathered

- name: Keep only rp100 (every other router port is removed)
  ale.aos8.aos8_ip_interface_rtr_port:
    config:
      - if_name: rp100
        vlan: 4080
        address: 10.40.0.2
        mask: 255.255.255.0
        port: 1/1/8
        tag_mode: tagged
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no ip interface "rp101"
# vrf RED no ip interface "rp102"

- name: Show the command for a router port without connecting to the switch
  ale.aos8.aos8_ip_interface_rtr_port:
    config:
      - if_name: uplink
        vlan: 4000
        address: 10.0.0.1/31
        linkagg: 1
        tag_mode: untagged
    state: rendered

# Value returned as rendered
# --------------------------
# - ip interface "uplink" address 10.0.0.1 mask 255.255.255.254 vlan 4000 rtr-port linkagg 1 untagged

- name: Convert configuration lines into structured data
  ale.aos8.aos8_ip_interface_rtr_port:
    running_config: |
      ip interface "users" address 10.20.0.1 mask 255.255.255.0 vlan 20 ifindex 1
      ip interface "uplink" address 10.44.0.1 mask 255.255.255.0 vlan 4084 rtr-port linkagg 7 untagged ifindex 12
    state: parsed

# Value returned as parsed
# ------------------------
# - if_name: uplink
#   port_type: linkagg
#   tag_mode: untagged
#   vlan: 4084
#   linkagg: 7
#   address: 10.44.0.1
#   mask: 255.255.255.0
#   ifindex: 12

- name: Remove a router port
  ale.aos8.aos8_ip_interface_rtr_port:
    config:
      - if_name: rp100
    state: deleted

# Commands sent to the switch
# ---------------------------
# no ip interface "rp100"

- name: Remove every router port
  ale.aos8.aos8_ip_interface_rtr_port:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no ip interface "rp105"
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
    - ip interface "rp100" address 10.40.0.1 mask 255.255.255.0 vlan 4080 rtr-port port 1/1/5 untagged
    - ip interface "rp101" address 10.41.0.1 mask 255.255.255.0 vlan 4081 rtr-port linkagg 7 tagged
    - vrf RED ip interface "rp102" address 10.42.0.1 mask 255.255.255.0 vlan 4082 rtr-port port 1/1/6
      untagged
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
    - if_name: uplink
      port_type: linkagg
      tag_mode: untagged
      vlan: 4084
      linkagg: 7
      address: 10.44.0.1
      mask: 255.255.255.0
      ifindex: 12
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - ip interface "uplink" address 10.0.0.1 mask 255.255.255.254 vlan 4000 rtr-port linkagg 1 untagged
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_interface_rtr_port.ip_interface_rtr_port import (
    IpInterfaceRtrPortArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.ip_interface_rtr_port.ip_interface_rtr_port import (
    IpInterfaceRtrPort,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IpInterfaceRtrPortArgs.argument_spec,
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

    result = IpInterfaceRtrPort(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
