#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_linkagg_static_port_agg
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_linkagg_static_port_agg
short_description: Resource module to configure the ports of static link aggregates
description:
  - This module puts ports in static link aggregates and removes them on Alcatel-Lucent Enterprise OmniSwitch
    devices running AOS 8.
version_added: 1.2.0
author:
  - ALE AOS8 Ansible Collection Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - In new playbooks, prefer M(ale.aos8.aos8_lag_interfaces), which has the options of several modules
    in one.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The static link aggregate must exist. M(ale.aos8.aos8_linkagg_static_agg_size) creates it.
  - To move a port to another link aggregate, the module first removes it from the current one.
  - AOS refuses a port that has other configuration, such as a tagged VLAN.
options:
  config:
    description:
      - A list of ports.
    type: list
    elements: dict
    suboptions:
      port:
        description:
          - Port, as in C(1/1/1).
        type: str
        required: true
      port_range_end:
        description:
          - Last port of a range that starts with O(config[].port), as in V(5) for ports C(1/1/1) to
            C(1/1/5).
        type: int
      agg_id:
        description:
          - Static link aggregate of the port. It is needed, except with O(state=deleted).
        type: int
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot linkagg) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) does the same as C(merged).
      - C(overridden) makes the whole resource match the task. Ports found in a static link aggregate
        that are not in the task are removed from it.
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
- name: Put ports in static link aggregates
  ale.aos8.aos8_linkagg_static_port_agg:
    config:
      - port: 1/1/5
        port_range_end: 6
        agg_id: 40
      - port: 1/1/7
        agg_id: 41
    state: merged

# Commands sent to the switch
# ---------------------------
# linkagg static port 1/1/5 agg 40
# linkagg static port 1/1/6 agg 40
# linkagg static port 1/1/7 agg 41

- name: Move a port to another static link aggregate
  ale.aos8.aos8_linkagg_static_port_agg:
    config:
      - port: 1/1/6
        agg_id: 41
    state: replaced

# Commands sent to the switch
# ---------------------------
# no linkagg static port 1/1/6
# linkagg static port 1/1/6 agg 41

- name: Read the ports of static link aggregates from the switch
  ale.aos8.aos8_linkagg_static_port_agg:
    state: gathered

- name: Keep only one port (every other one is removed from its static link aggregate)
  ale.aos8.aos8_linkagg_static_port_agg:
    config:
      - port: 1/1/5
        agg_id: 40
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no linkagg static port 1/1/6
# no linkagg static port 1/1/7

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_linkagg_static_port_agg:
    config:
      - port: 1/1/1
        agg_id: 5
    state: rendered

# Value returned as rendered
# --------------------------
# - linkagg static port 1/1/1 agg 5

- name: Convert configuration lines into structured data
  ale.aos8.aos8_linkagg_static_port_agg:
    running_config: "linkagg static agg 3 size 2 admin-state enable \nlinkagg static port 1/1/1 agg\
      \ 3\n"
    state: parsed

# Value returned as parsed
# ------------------------
# - port: 1/1/1
#   agg_id: 3

- name: Remove a port from its static link aggregate
  ale.aos8.aos8_linkagg_static_port_agg:
    config:
      - port: 1/1/5
    state: deleted

# Commands sent to the switch
# ---------------------------
# no linkagg static port 1/1/5

- name: Remove every port from the static link aggregates
  ale.aos8.aos8_linkagg_static_port_agg:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no linkagg static port 1/1/9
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
    - linkagg static port 1/1/5 agg 40
    - linkagg static port 1/1/6 agg 40
    - linkagg static port 1/1/7 agg 41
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
    - port: 1/1/1
      agg_id: 3
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - linkagg static port 1/1/1 agg 5
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.linkagg_static_port_agg.linkagg_static_port_agg import (
    LinkaggStaticPortAggArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.linkagg_static_port_agg.linkagg_static_port_agg import (
    LinkaggStaticPortAgg,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=LinkaggStaticPortAggArgs.argument_spec,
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

    result = LinkaggStaticPortAgg(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
