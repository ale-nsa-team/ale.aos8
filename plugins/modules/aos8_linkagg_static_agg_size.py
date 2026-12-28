#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_linkagg_static_agg_size
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_linkagg_static_agg_size
short_description: Resource module to configure static link aggregates
description:
  - This module manages static link aggregates on Alcatel-Lucent Enterprise OmniSwitch devices running
    AOS 8.
version_added: 1.2.0
author:
  - Ansible Network Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - In new playbooks, prefer M(ale.aos8.aos8_lag_interfaces), which has the options of several modules
    in one.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - AOS cannot change the size of a link aggregate. The module removes the link aggregate and creates
    it again. AOS refuses to remove it while ports are in it. M(ale.aos8.aos8_linkagg_static_port_agg)
    manages the ports.
  - Changing the hashing algorithm can interrupt the traffic for a short time.
options:
  config:
    description:
      - A list of static link aggregates.
    type: list
    elements: dict
    suboptions:
      agg_id:
        description:
          - Number of the link aggregate.
        type: int
        required: true
      agg_id_range_end:
        description:
          - Last link aggregate of a range that starts with O(config[].agg_id).
        type: int
      size:
        description:
          - Number of ports the link aggregate can have. It is needed to create a link aggregate.
        type: int
      name:
        description:
          - Name of the link aggregate. It can contain spaces.
        type: str
      admin_state:
        description:
          - Enables or disables the link aggregate. A new link aggregate is enabled.
        type: str
        choices:
          - enable
          - disable
      multi_chassis_active:
        description:
          - AOS 8 does not support this option. The module fails when it is V(true).
        type: bool
      hash:
        description:
          - Hashing algorithm. The default one is V(source-and-destination-ip).
        type: str
        choices:
          - source-mac
          - destination-mac
          - source-and-destination-mac
          - source-ip
          - destination-ip
          - source-and-destination-ip
          - tunnel-protocol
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
      - C(replaced) makes each given entry match the task exactly. Attributes that are left out go back
        to their default value.
      - C(overridden) makes the whole resource match the task. Entries found on the switch that are
        not in the task are removed.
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
- name: Create static link aggregates
  ale.aos8.aos8_linkagg_static_agg_size:
    config:
      - agg_id: 40
        size: 2
        name: to core
      - agg_id: 41
        agg_id_range_end: 42
        size: 4
        hash: destination-mac
    state: merged

# Commands sent to the switch
# ---------------------------
# linkagg static agg 40 size 2
# linkagg static agg 40 name "to core"
# linkagg static agg 41 size 4 hash destination-mac
# linkagg static agg 42 size 4 hash destination-mac

- name: Change attributes of a static link aggregate
  ale.aos8.aos8_linkagg_static_agg_size:
    config:
      - agg_id: 40
        name: core
        admin_state: disable
        hash: source-mac
    state: merged

# Commands sent to the switch
# ---------------------------
# linkagg static agg 40 name "core"
# linkagg static agg 40 hash source-mac
# linkagg static agg 40 admin-state disable

- name: Change the size of a static link aggregate without ports (it is created again)
  ale.aos8.aos8_linkagg_static_agg_size:
    config:
      - agg_id: 41
        size: 8
        hash: source-and-destination-mac
    state: merged

# Commands sent to the switch
# ---------------------------
# no linkagg static agg 41
# linkagg static agg 41 size 8 hash source-and-destination-mac admin-state enable

- name: Read the static link aggregates from the switch
  ale.aos8.aos8_linkagg_static_agg_size:
    state: gathered

- name: Make a static link aggregate match the task exactly
  ale.aos8.aos8_linkagg_static_agg_size:
    config:
      - agg_id: 40
        size: 2
        admin_state: enable
    state: replaced

# Commands sent to the switch
# ---------------------------
# no linkagg static agg 40 name
# linkagg static agg 40 hash source-and-destination-ip
# linkagg static agg 40 admin-state enable

- name: Keep only two static link aggregates (every other one is removed)
  ale.aos8.aos8_linkagg_static_agg_size:
    config:
      - agg_id: 40
        size: 2
        hash: source-ip
      - agg_id: 42
        size: 4
        hash: destination-ip
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no linkagg static agg 41
# no linkagg static agg 43
# linkagg static agg 40 hash source-ip
# linkagg static agg 42 hash destination-ip

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_linkagg_static_agg_size:
    config:
      - agg_id: 5
        size: 2
        admin_state: disable
        hash: source-and-destination-ip
    state: rendered

# Value returned as rendered
# --------------------------
# - linkagg static agg 5 size 2 hash source-and-destination-ip admin-state disable

- name: Convert configuration lines into structured data
  ale.aos8.aos8_linkagg_static_agg_size:
    running_config: "linkagg static agg 3 size 2 admin-state enable \nlinkagg static agg 3 name \"to\
      \ core\"\nlinkagg lacp agg 4 size 2 admin-state enable \n"
    state: parsed

# Value returned as parsed
# ------------------------
# - agg_id: 3
#   size: 2
#   admin_state: enable
#   name: to core

- name: Remove a static link aggregate
  ale.aos8.aos8_linkagg_static_agg_size:
    config:
      - agg_id: 40
    state: deleted

# Commands sent to the switch
# ---------------------------
# no linkagg static agg 40

- name: Remove every static link aggregate
  ale.aos8.aos8_linkagg_static_agg_size:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no linkagg static agg 42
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
    - linkagg static agg 40 size 2
    - linkagg static agg 40 name "to core"
    - linkagg static agg 41 size 4 hash destination-mac
    - linkagg static agg 42 size 4 hash destination-mac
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
    - agg_id: 3
      size: 2
      admin_state: enable
      name: to core
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - linkagg static agg 5 size 2 hash source-and-destination-ip admin-state disable
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.linkagg_static_agg_size.linkagg_static_agg_size import (
    LinkaggStaticAggSizeArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.linkagg_static_agg_size.linkagg_static_agg_size import (
    LinkaggStaticAggSize,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=LinkaggStaticAggSizeArgs.argument_spec,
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

    result = LinkaggStaticAggSize(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
