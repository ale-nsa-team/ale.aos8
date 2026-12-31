#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_lldp_global
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_lldp_global
short_description: Resource module to configure LLDP on the switch
description:
  - This module manages LLDP for the whole switch, with the agent for the nearest bridge, on Alcatel-Lucent
    Enterprise OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The settings of a port, and the ones of the other LLDP agents, are not read.
  - A setting of the switch replaces the same setting of the ports. When the ports do not all have the
    same value, AOS no longer has a value for the switch, and the module sets it again when it is in
    the task.
  - Nothing is sent when the switch already has the value.
options:
  config:
    description:
      - The LLDP configuration.
    type: dict
    suboptions:
      enabled:
        description:
          - Sends and receives LLDP frames. The default value is V(true). A switch that only sends or
            only receives them has V(true).
        type: bool
      timer:
        description:
          - Time between two frames, in seconds, from 5 to 32768. The default value is V(30).
        type: int
      hold_multiplier:
        description:
          - Number of O(config.timer) after which the neighbor forgets the switch, from 2 to 10. The
            default value is V(4).
        type: int
      reinit:
        description:
          - Time before a port starts again after a change of its state, in seconds, from 1 to 10. The
            default value is V(2).
        type: int
      tlv_select:
        description:
          - The optional information in the frames.
        type: dict
        suboptions:
          management_address:
            description:
              - Sends the management address. The default value is V(false).
            type: bool
          port_description:
            description:
              - Sends the description of the port. The default value is V(false).
            type: bool
          system_capabilities:
            description:
              - Sends the capabilities of the switch. The default value is V(true).
            type: bool
          system_description:
            description:
              - Sends the description of the switch. The default value is V(false).
            type: bool
          system_name:
            description:
              - Sends the name of the switch. The default value is V(false).
            type: bool
          port_vlan:
            description:
              - Sends the default VLAN of the port. AOS changes it together with O(config.tlv_select.vlan_name).
                The default value is V(false).
            type: bool
          vlan_name:
            description:
              - Sends the names of the VLANs. AOS changes it together with O(config.tlv_select.port_vlan).
                The default value is V(false).
            type: bool
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot lldp) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) makes the LLDP configuration match the task exactly. The options that are left out
        go back to their default value.
      - C(overridden) does the same as C(replaced).
      - C(deleted) puts every option back to its default value. O(config) is not needed.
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
- name: Announce the name, the description and the address of the switch
  ale.aos8.aos8_lldp_global:
    config:
      tlv_select:
        system_name: true
        system_description: true
        port_description: true
        management_address: true
    state: merged

# Commands sent to the switch
# ---------------------------
# lldp nearest-bridge chassis tlv management management-address enable
# lldp nearest-bridge chassis tlv management port-description enable
# lldp nearest-bridge chassis tlv management system-description enable
# lldp nearest-bridge chassis tlv management system-name enable

- name: Change the timers
  ale.aos8.aos8_lldp_global:
    config:
      enabled: true
      timer: 40
      hold_multiplier: 6
      reinit: 4
    state: merged

# Commands sent to the switch
# ---------------------------
# lldp transmit interval 40
# lldp transmit hold-multiplier 6
# lldp reinit delay 4

- name: Announce the VLANs, and no longer the capabilities
  ale.aos8.aos8_lldp_global:
    config:
      tlv_select:
        port_vlan: true
        vlan_name: true
        system_capabilities: false
    state: merged

# Commands sent to the switch
# ---------------------------
# lldp nearest-bridge chassis tlv management system-capabilities disable
# lldp nearest-bridge chassis tlv dot1 port-vlan enable

- name: Read the LLDP configuration from the switch
  ale.aos8.aos8_lldp_global:
    state: gathered

- name: Make the LLDP configuration match the task exactly
  ale.aos8.aos8_lldp_global:
    config:
      enabled: false
      timer: 60
      tlv_select:
        system_name: true
    state: replaced

# Commands sent to the switch
# ---------------------------
# lldp nearest-bridge chassis lldpdu disable
# lldp transmit interval 60
# lldp transmit hold-multiplier 4
# lldp reinit delay 2
# lldp nearest-bridge chassis tlv management management-address disable
# lldp nearest-bridge chassis tlv management port-description disable
# lldp nearest-bridge chassis tlv management system-capabilities enable
# lldp nearest-bridge chassis tlv management system-description disable
# lldp nearest-bridge chassis tlv dot1 port-vlan disable

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_lldp_global:
    config:
      hold_multiplier: 3
      tlv_select:
        system_name: true
    state: rendered

# Value returned as rendered
# --------------------------
# - lldp transmit hold-multiplier 3
# - lldp nearest-bridge chassis tlv management system-name enable

- name: Convert configuration lines into structured data
  ale.aos8.aos8_lldp_global:
    running_config: |
      lldp transmit interval 40
      lldp nearest-bridge chassis tlv management port-description enable system-name enable
    state: parsed

# Value returned as parsed
# ------------------------
# timer: 40
# tlv_select:
#   port_description: true
#   system_name: true

- name: Put LLDP back to its default values
  ale.aos8.aos8_lldp_global:
    state: deleted

# Commands sent to the switch
# ---------------------------
# lldp transmit interval 30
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
    - lldp nearest-bridge chassis tlv management management-address enable
    - lldp nearest-bridge chassis tlv management port-description enable
    - lldp nearest-bridge chassis tlv management system-description enable
    - lldp nearest-bridge chassis tlv management system-name enable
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
    timer: 40
    tlv_select:
      port_description: true
      system_name: true
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - lldp transmit hold-multiplier 3
    - lldp nearest-bridge chassis tlv management system-name enable
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.lldp_global.lldp_global import (
    LldpGlobalArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.lldp_global.lldp_global import (
    LldpGlobal,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=LldpGlobalArgs.argument_spec,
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

    result = LldpGlobal(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
