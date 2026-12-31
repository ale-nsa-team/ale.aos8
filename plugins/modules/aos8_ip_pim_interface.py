#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_ip_pim_interface
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_ip_pim_interface
short_description: Resource module to configure PIM interfaces
description:
  - This module manages PIM interfaces on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - Ho Le (!UNKNOWN)
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - PIM must be loaded in the VRF, with the command C(ip load pim).
  - The IP interface must be associated with a VLAN.
  - O(config[].joinprune_mtu) and O(config[].joinprune_delay) are only supported on the OmniSwitch 6860
    and 6900. They were not tested on a switch.
options:
  config:
    description:
      - A list of PIM interfaces.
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
      stub:
        description:
          - 'Makes the interface a stub: it sends no PIM packet and ignores the ones it receives. The
            default value is V(false).'
        type: bool
      hello_interval:
        description:
          - Time between two Hello messages, in seconds, from 0 to 18000. The default value is 30.
        type: int
      triggered_hello:
        description:
          - Longest time before a triggered Hello message, in seconds, from 0 to 60. The default value
            is 5.
        type: int
      joinprune_interval:
        description:
          - Time between two Join/Prune messages, in seconds, from 0 to 18000. The default value is
            60.
        type: int
      hello_holdtime:
        description:
          - Hold time given in the Hello messages, in seconds, from 0 to 65535. The default value is
            105.
        type: int
      joinprune_holdtime:
        description:
          - Hold time given in the Join/Prune messages, in seconds, from 0 to 65535. The default value
            is 210.
        type: int
      prune_delay:
        description:
          - Propagation delay expected on the network, in milliseconds, from 0 to 32767. The default
            value is 500.
        type: int
      override_interval:
        description:
          - Override interval given in the Hello messages, in milliseconds. The default value is 2500.
        type: int
      dr_priority:
        description:
          - Priority to become the designated router, from 1 to 192. The highest one wins. The default
            value is 1.
        type: int
      prune_limit_interval:
        description:
          - Shortest time between two Prune messages, in seconds, from 0 to 65535. It is used in dense
            mode. The default value is 60.
        type: int
      graft_retry_interval:
        description:
          - Shortest time between two Graft messages, in seconds, from 0 to 65535. It is used in dense
            mode. The default value is 3.
        type: int
      df_election_robustness:
        description:
          - Number of lost messages that makes the election of the designated forwarder fail, from 1
            to 65535. The default value is 3.
        type: int
      joinprune_mtu:
        description:
          - Largest size of the Join/Prune packets, in bytes, from 0 to 9198. The default value is 0.
        type: int
      joinprune_delay:
        description:
          - Delay of the Join/Prune messages, in milliseconds, from 0 to 32767. The default value is
            0.
        type: int
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot ipmr) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) makes each given entry match the task exactly. Attributes that are left out go back
        to their default value.
      - C(overridden) makes the whole resource match the task. PIM interfaces found on the switch that
        are not in the task are removed, in every VRF.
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
- name: Create PIM interfaces, one of them a stub in a VRF
  ale.aos8.aos8_ip_pim_interface:
    config:
      - if_name: val 31
      - if_name: red33
        vrf_name: RED
        stub: true
    state: merged

# Commands sent to the switch
# ---------------------------
# ip pim interface "val 31"
# vrf RED ip pim interface "red33" stub

- name: Give an existing interface and a new one in the same list
  ale.aos8.aos8_ip_pim_interface:
    config:
      - if_name: val 31
        default: true
        stub: false
      - if_name: val32
        dr_priority: 5
        hello_interval: 40
    state: merged

# Commands sent to the switch
# ---------------------------
# ip pim interface "val32" hello-interval 40 dr-priority 5

- name: Read the PIM interfaces from the switch
  ale.aos8.aos8_ip_pim_interface:
    state: gathered

- name: Make an interface match the task exactly (the rest goes back to the default values)
  ale.aos8.aos8_ip_pim_interface:
    config:
      - if_name: val32
        dr_priority: 7
    state: replaced

# Commands sent to the switch
# ---------------------------
# ip pim interface "val32" hello-interval 30 dr-priority 7

- name: Remove the stub setting
  ale.aos8.aos8_ip_pim_interface:
    config:
      - if_name: red33
        vrf_name: RED
        stub: false
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED ip pim interface "red33" no stub

- name: Keep only one PIM interface (every other one is removed)
  ale.aos8.aos8_ip_pim_interface:
    config:
      - if_name: val32
        dr_priority: 7
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no ip pim interface "val 31"
# vrf RED no ip pim interface "red33"

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_ip_pim_interface:
    config:
      - if_name: users
        joinprune_mtu: 1400
        joinprune_delay: 100
        stub: true
    state: rendered

# Value returned as rendered
# --------------------------
# - ip pim interface "users" joinprune-mtu 1400 joinprune-delay 100 stub

- name: Convert configuration lines into structured data
  ale.aos8.aos8_ip_pim_interface:
    running_config: "ip load pim\nip pim interface \"users\" hello-interval 60 dr-priority 5 stub\n\
      vrf RED ip pim interface \"red33\" \n"
    state: parsed

# Value returned as parsed
# ------------------------
# - if_name: users
#   hello_interval: 60
#   dr_priority: 5
#   stub: true
# - if_name: red33
#   vrf_name: RED

- name: Remove a PIM interface
  ale.aos8.aos8_ip_pim_interface:
    config:
      - if_name: val32
    state: deleted

# Commands sent to the switch
# ---------------------------
# no ip pim interface "val32"

- name: Remove every PIM interface
  ale.aos8.aos8_ip_pim_interface:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no ip pim interface "val 31"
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
    - ip pim interface "val 31"
    - vrf RED ip pim interface "red33" stub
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
      hello_interval: 60
      dr_priority: 5
      stub: true
    - if_name: red33
      vrf_name: RED
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - ip pim interface "users" joinprune-mtu 1400 joinprune-delay 100 stub
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_pim_interface.ip_pim_interface import (
    IpPimInterfaceArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.ip_pim_interface.ip_pim_interface import (
    IpPimInterface,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IpPimInterfaceArgs.argument_spec,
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

    result = IpPimInterface(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
