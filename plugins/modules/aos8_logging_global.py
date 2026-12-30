#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_logging_global
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_logging_global
short_description: Resource module to configure the switch log
description:
  - This module manages the messages of the switch log that are shown on the console of Alcatel-Lucent
    Enterprise OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
options:
  config:
    description:
      - The configuration of the switch log.
    type: dict
    suboptions:
      console:
        description:
          - The messages on the console.
        type: dict
        suboptions:
          state:
            description:
              - V(disabled) shows no message. V(enabled) without O(config.console.severity) shows the
                messages of the default level.
            type: str
            choices:
              - enabled
              - disabled
          severity:
            description:
              - The least important messages to show, in the order of the list. The default value is
                V(info). It cannot be given with O(config.console.state=disabled).
            type: str
            choices:
              - alarm
              - error
              - alert
              - warning
              - info
              - debug1
              - debug2
              - debug3
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot system) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) makes the configuration match the task exactly.
      - C(overridden) does the same as C(replaced).
      - C(deleted) shows the messages of the default level again. O(config) is not needed.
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
- name: Show no message on the console
  ale.aos8.aos8_logging_global:
    config:
      console:
        state: disabled
    state: merged

# Commands sent to the switch
# ---------------------------
# swlog console level off

- name: Read the configuration from the switch
  ale.aos8.aos8_logging_global:
    state: gathered

- name: Show the warnings and what is more important
  ale.aos8.aos8_logging_global:
    config:
      console:
        severity: warning
    state: merged

# Commands sent to the switch
# ---------------------------
# swlog console level warning

- name: Make the configuration match the task exactly
  ale.aos8.aos8_logging_global:
    config:
      console:
        severity: error
    state: replaced

# Commands sent to the switch
# ---------------------------
# swlog console level error

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_logging_global:
    config:
      console:
        severity: alert
    state: rendered

# Value returned as rendered
# --------------------------
# - swlog console level alert

- name: Convert configuration lines into structured data
  ale.aos8.aos8_logging_global:
    running_config: |
      system timezone PST
      swlog console level off
    state: parsed

# Value returned as parsed
# ------------------------
# console:
#   state: disabled

- name: Go back to the default level
  ale.aos8.aos8_logging_global:
    state: deleted

# Commands sent to the switch
# ---------------------------
# swlog console level info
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
    - swlog console level off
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
    console:
      state: disabled
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - swlog console level alert
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.logging_global.logging_global import (
    LoggingGlobalArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.logging_global.logging_global import (
    LoggingGlobal,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=LoggingGlobalArgs.argument_spec,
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

    result = LoggingGlobal(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
