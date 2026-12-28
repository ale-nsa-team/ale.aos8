#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_ip_ospf_spf_timer
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_ip_ospf_spf_timer
short_description: Resource module to configure the OSPF SPF timers
description:
  - This module manages the SPF timers of OSPF in a VRF on Alcatel-Lucent Enterprise OmniSwitch devices
    running AOS 8.
version_added: 1.2.0
author:
  - Samuel Yip Kah Yean (@samuelyip74)
  - Mathias Guillemot (@mathias-gt)
notes:
  - In new playbooks, prefer M(ale.aos8.aos8_ospfv2), which has the options of several modules in one.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - OSPF must be loaded in the VRF. M(ale.aos8.aos8_ip_load_ospf) loads it.
  - AOS removes this setting from its configuration when it has its default value, so C(deleted) sets
    the default value. They are a delay of 5 seconds and a hold time of 10 seconds.
options:
  config:
    description:
      - The SPF timers. They apply to one VRF. At least one of them is needed, except with O(state=deleted)
        and O(state=gathered).
    type: dict
    suboptions:
      delay:
        description:
          - Time between a change of the topology and the start of the SPF calculation, in seconds,
            from 0 to 65535.
        type: int
      hold:
        description:
          - Time between two SPF calculations, in seconds, from 0 to 65535.
        type: int
      vrf_name:
        description:
          - Name of the VRF. The default VRF is used when it is left out.
        type: str
      default:
        description:
          - Says that the entry is in the default VRF, which is the case when O(config.vrf_name) is
            left out.
        type: bool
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
      - C(replaced) sets the given timers. A timer left out goes back to its default value.
      - C(overridden) does the same as C(replaced).
      - C(deleted) puts both timers back to their default value, in the VRF given in O(config) or in
        the default VRF.
      - C(gathered) reads the configuration of the VRF given in O(config) from the switch, or of the
        default VRF, and returns it as RV(gathered). Nothing is changed.
      - C(rendered) returns the commands for the given configuration as RV(rendered), without connecting
        to the switch.
      - C(parsed) converts the text given in O(running_config) into structured data for the default
        VRF, returned as RV(parsed), without connecting to the switch.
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
- name: Set both SPF timers
  ale.aos8.aos8_ip_ospf_spf_timer:
    config:
      delay: 20
      hold: 35
    state: merged

# Commands sent to the switch
# ---------------------------
# ip ospf spf-timer delay 20
# ip ospf spf-timer hold 35

- name: Change one SPF timer
  ale.aos8.aos8_ip_ospf_spf_timer:
    config:
      delay: 0
    state: merged

# Commands sent to the switch
# ---------------------------
# ip ospf spf-timer delay 0

- name: Set an SPF timer in a VRF
  ale.aos8.aos8_ip_ospf_spf_timer:
    config:
      vrf_name: RED
      hold: 50
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED ip ospf spf-timer hold 50

- name: Read the SPF timers of the default VRF
  ale.aos8.aos8_ip_ospf_spf_timer:
    state: gathered

- name: Read the SPF timers of a VRF
  ale.aos8.aos8_ip_ospf_spf_timer:
    config:
      vrf_name: RED
    state: gathered

- name: Set only the hold time (the delay goes back to its default value)
  ale.aos8.aos8_ip_ospf_spf_timer:
    config:
      hold: 25
    state: replaced

# Commands sent to the switch
# ---------------------------
# ip ospf spf-timer delay 5
# ip ospf spf-timer hold 25

- name: Go back to the default values
  ale.aos8.aos8_ip_ospf_spf_timer:
    config:
      delay: 5
      hold: 10
    state: overridden

# Commands sent to the switch
# ---------------------------
# ip ospf spf-timer hold 10

- name: Put the timers of a VRF back to their default values
  ale.aos8.aos8_ip_ospf_spf_timer:
    config:
      vrf_name: RED
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf RED ip ospf spf-timer hold 10

- name: Put the timers back to their default values
  ale.aos8.aos8_ip_ospf_spf_timer:
    state: deleted

# Commands sent to the switch
# ---------------------------
# ip ospf spf-timer delay 5
# ip ospf spf-timer hold 10

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_ip_ospf_spf_timer:
    config:
      delay: 1
      hold: 2
      vrf_name: BLUE
    state: rendered

# Value returned as rendered
# --------------------------
# - vrf BLUE ip ospf spf-timer delay 1
# - vrf BLUE ip ospf spf-timer hold 2

- name: Convert configuration lines into structured data
  ale.aos8.aos8_ip_ospf_spf_timer:
    running_config: "ip ospf spf-timer delay 3 \nvrf RED ip ospf spf-timer hold 4 \n"
    state: parsed

# Value returned as parsed
# ------------------------
# delay: 3
# hold: 10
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
    - ip ospf spf-timer delay 20
    - ip ospf spf-timer hold 35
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
    delay: 3
    hold: 10
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vrf BLUE ip ospf spf-timer delay 1
    - vrf BLUE ip ospf spf-timer hold 2
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_ospf_spf_timer.ip_ospf_spf_timer import (
    IpOspfSpfTimerArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.ip_ospf_spf_timer.ip_ospf_spf_timer import (
    IpOspfSpfTimer,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IpOspfSpfTimerArgs.argument_spec,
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

    result = IpOspfSpfTimer(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
