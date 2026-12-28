#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_ip_bfd_echo_interval
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_ip_bfd_echo_interval
short_description: Resource module to configure the BFD minimum echo receive interval
description:
  - This module manages the BFD minimum echo receive interval of the switch on Alcatel-Lucent Enterprise
    OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - ALE AOS8 Collection (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - In new playbooks, prefer M(ale.aos8.aos8_bfd_global), which has the options of several modules in
    one.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - AOS refuses the change while BFD is enabled. Disable it first with M(ale.aos8.aos8_ip_bfd_admin_state).
    The module does not do it, because it stops every BFD session.
  - BFD interfaces that already exist keep the value they had. AOS then shows it in their own configuration.
  - AOS removes this setting from its configuration when it has its default value, so C(deleted) sets
    the default value. It is 300.
options:
  config:
    description:
      - The BFD minimum echo receive interval.
    type: dict
    suboptions:
      echo_interval:
        description:
          - Minimum echo receive interval, in milliseconds.
        type: int
        required: true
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
      - C(overridden) does the same as C(merged).
      - C(deleted) puts the setting back to its default value. O(config) is not needed.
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
- name: Set the BFD minimum echo receive interval
  ale.aos8.aos8_ip_bfd_echo_interval:
    config:
      echo_interval: 200
    state: merged

# Commands sent to the switch
# ---------------------------
# ip bfd echo-interval 200

- name: Set another BFD minimum echo receive interval, replaced state
  ale.aos8.aos8_ip_bfd_echo_interval:
    config:
      echo_interval: 350
    state: replaced

# Commands sent to the switch
# ---------------------------
# ip bfd echo-interval 350

- name: Read the BFD minimum echo receive interval from the switch
  ale.aos8.aos8_ip_bfd_echo_interval:
    state: gathered

- name: Set another BFD minimum echo receive interval, overridden state
  ale.aos8.aos8_ip_bfd_echo_interval:
    config:
      echo_interval: 200
    state: overridden

# Commands sent to the switch
# ---------------------------
# ip bfd echo-interval 200

- name: Put the BFD minimum echo receive interval back to its default value
  ale.aos8.aos8_ip_bfd_echo_interval:
    state: deleted

# Commands sent to the switch
# ---------------------------
# ip bfd echo-interval 300

- name: Show the command without connecting to the switch
  ale.aos8.aos8_ip_bfd_echo_interval:
    config:
      echo_interval: 100
    state: rendered

# Value returned as rendered
# --------------------------
# - ip bfd echo-interval 100

- name: Convert configuration lines into structured data
  ale.aos8.aos8_ip_bfd_echo_interval:
    running_config: |
      ip bfd echo-interval 200
      ip bfd interface "t20" echo-interval 300
    state: parsed

# Value returned as parsed
# ------------------------
# echo_interval: 200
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
    - ip bfd echo-interval 200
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
    echo_interval: 200
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - ip bfd echo-interval 100
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_bfd_echo_interval.ip_bfd_echo_interval import (
    IpBfdEchoIntervalArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.ip_bfd_echo_interval.ip_bfd_echo_interval import (
    IpBfdEchoInterval,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IpBfdEchoIntervalArgs.argument_spec,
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

    result = IpBfdEchoInterval(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
