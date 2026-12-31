#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_linkagg_lacp_agg_actor_admin_key
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_linkagg_lacp_agg_actor_admin_key
short_description: Resource module to configure the actor administrative key of LACP link aggregates
description:
  - This module manages the actor administrative key of LACP link aggregates on Alcatel-Lucent Enterprise
    OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - In new playbooks, prefer M(ale.aos8.aos8_lag_interfaces), which has the options of several modules
    in one.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The link aggregate must exist. M(ale.aos8.aos8_linkagg_lacp_agg_size) creates it, and can set the
    actor administrative key too.
options:
  config:
    description:
      - A list of LACP link aggregates.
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
      actor_admin_key:
        description:
          - Administrative key, from 1 to 65535. The ports with the same key join this link aggregate.
            It is needed, except with O(state=deleted).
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
      - C(overridden) makes the whole resource match the task. The LACP link aggregates that are not
        in the task lose their actor administrative key.
      - C(deleted) removes the actor administrative key of the given LACP link aggregates. Without O(config),
        this is done for every LACP link aggregate.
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
- name: Set the actor administrative key of a range of LACP link aggregates
  ale.aos8.aos8_linkagg_lacp_agg_actor_admin_key:
    config:
      - agg_id: 40
        actor_admin_key: 140
        agg_id_range_end: 41
    state: merged

# Commands sent to the switch
# ---------------------------
# linkagg lacp agg 40 actor admin-key 140
# linkagg lacp agg 41 actor admin-key 140

- name: Change one and set another one in the same list
  ale.aos8.aos8_linkagg_lacp_agg_actor_admin_key:
    config:
      - agg_id: 40
        actor_admin_key: 140
      - agg_id: 41
        actor_admin_key: 141
      - agg_id: 42
        actor_admin_key: 141
    state: merged

# Commands sent to the switch
# ---------------------------
# linkagg lacp agg 41 actor admin-key 141
# linkagg lacp agg 42 actor admin-key 141

- name: Read the actor administrative key of the LACP link aggregates from the switch
  ale.aos8.aos8_linkagg_lacp_agg_actor_admin_key:
    state: gathered

- name: Change the actor administrative key, replaced state
  ale.aos8.aos8_linkagg_lacp_agg_actor_admin_key:
    config:
      - agg_id: 40
        actor_admin_key: 141
    state: replaced

# Commands sent to the switch
# ---------------------------
# linkagg lacp agg 40 actor admin-key 141

- name: Keep the actor administrative key of one LACP link aggregate only
  ale.aos8.aos8_linkagg_lacp_agg_actor_admin_key:
    config:
      - agg_id: 40
        actor_admin_key: 140
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no linkagg lacp agg 41 actor admin-key
# no linkagg lacp agg 42 actor admin-key
# linkagg lacp agg 40 actor admin-key 140

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_linkagg_lacp_agg_actor_admin_key:
    config:
      - agg_id: 5
        actor_admin_key: 140
    state: rendered

# Value returned as rendered
# --------------------------
# - linkagg lacp agg 5 actor admin-key 140

- name: Convert configuration lines into structured data
  ale.aos8.aos8_linkagg_lacp_agg_actor_admin_key:
    running_config: "linkagg lacp agg 5 size 2 admin-state enable \nlinkagg lacp agg 5 actor admin-key\
      \ 140\n"
    state: parsed

# Value returned as parsed
# ------------------------
# - agg_id: 5
#   actor_admin_key: 140

- name: Remove the actor administrative key of a LACP link aggregate
  ale.aos8.aos8_linkagg_lacp_agg_actor_admin_key:
    config:
      - agg_id: 40
    state: deleted

# Commands sent to the switch
# ---------------------------
# no linkagg lacp agg 40 actor admin-key

- name: Remove the actor administrative key of every LACP link aggregate
  ale.aos8.aos8_linkagg_lacp_agg_actor_admin_key:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no linkagg lacp agg 41 actor admin-key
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
    - linkagg lacp agg 40 actor admin-key 140
    - linkagg lacp agg 41 actor admin-key 140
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
    - agg_id: 5
      actor_admin_key: 140
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - linkagg lacp agg 5 actor admin-key 140
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.linkagg_lacp_agg_actor_admin_key.linkagg_lacp_agg_actor_admin_key import (
    LinkaggLacpAggActorAdminKeyArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.linkagg_lacp_agg_actor_admin_key.linkagg_lacp_agg_actor_admin_key import (
    LinkaggLacpAggActorAdminKey,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=LinkaggLacpAggActorAdminKeyArgs.argument_spec,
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

    result = LinkaggLacpAggActorAdminKey(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
