#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_spb_interfaces
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_spb_interfaces
short_description: Resource module to configure the SPB interfaces
description:
  - This module enables SPB on ports and link aggregates, and manages their ISIS-SPB settings, on Alcatel-Lucent
    Enterprise OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - C(overridden) and C(deleted) can cut the switch from the fabric. Run them from a management network
    that does not use the fabric.
  - A link aggregate must exist. M(ale.aos8.aos8_lag_interfaces) creates it. AOS refuses to remove it
    while it is an SPB interface.
  - AOS refuses SPB on a service access port and on a port that is a member of a link aggregate.
  - M(ale.aos8.aos8_spb_global) manages the B-VLANs and the protocol.
options:
  config:
    description:
      - A list of ports and link aggregates. The port alone is enough to enable SPB.
    type: list
    elements: dict
    suboptions:
      port:
        description:
          - Port, for example V(1/1/1), or a range of ports, for example V(1/1/1-3). Each entry has
            either O(config[].port) or O(config[].agg_id).
        type: str
      agg_id:
        description:
          - Number of the link aggregate.
        type: int
      admin_state:
        description:
          - Administrative state of SPB on the interface. The default value is V(enable).
        type: str
        choices:
          - enable
          - disable
      type:
        description:
          - Type of the link. The default value is V(p2p).
          - With V(multi-access), AOS accepts a limited number of characters for the settings of an
            interface. The module refuses more.
        type: str
        choices:
          - p2p
          - multi-access
      metric:
        description:
          - Cost of the link, from 1 to 16777214. The default value is V(10).
        type: int
      hello_interval:
        description:
          - Time between two hello messages, in seconds, from 1 to 20000. The default value is V(9).
        type: int
      hello_multiplier:
        description:
          - Number of hello messages that can be lost before the neighbor is down, from 2 to 100. The
            default value is V(3).
        type: int
      priority:
        description:
          - Priority in the choice of the designated switch of a multi-access link, from 0 to 127. The
            default value is V(64).
        type: int
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot spb-isis) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) makes each given interface match the task exactly. Settings that are left out go
        back to their default value.
      - C(overridden) does the same, and removes SPB from the interfaces that are not in the task.
      - C(deleted) removes SPB from the given interfaces. Without O(config), it is removed from every
        interface.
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
- name: Enable SPB on the fabric links
  ale.aos8.aos8_spb_interfaces:
    config:
      - port: 1/1/21
      - port: 1/1/22-23
      - agg_id: 41
    state: merged

# Commands sent to the switch
# ---------------------------
# spb isis interface port 1/1/21
# spb isis interface port 1/1/22
# spb isis interface port 1/1/23
# spb isis interface linkagg 41

- name: Give settings to two links
  ale.aos8.aos8_spb_interfaces:
    config:
      - port: 1/1/22
        metric: 100
        hello_interval: 5
        hello_multiplier: 4
      - agg_id: 41
        metric: 50
        admin_state: disable
    state: merged

# Commands sent to the switch
# ---------------------------
# spb isis interface port 1/1/22 metric 100 hello-interval 5 hello-multiplier 4
# spb isis interface linkagg 41 metric 50 admin-state disable

- name: Use a link with several switches
  ale.aos8.aos8_spb_interfaces:
    config:
      - port: 1/1/23
        type: multi-access
        priority: 70
    state: merged

# Commands sent to the switch
# ---------------------------
# spb isis interface port 1/1/23 priority 70 type multi-access

- name: Read the configuration from the switch
  ale.aos8.aos8_spb_interfaces:
    state: gathered

- name: Make a link match the task exactly
  ale.aos8.aos8_spb_interfaces:
    config:
      - port: 1/1/22
        metric: 20
      - port: 1/1/23
        type: p2p
    state: replaced

# Commands sent to the switch
# ---------------------------
# spb isis interface port 1/1/22 metric 20 hello-interval 9 hello-multiplier 3
# spb isis interface port 1/1/23 priority 64 type p2p

- name: Keep SPB only on these links
  ale.aos8.aos8_spb_interfaces:
    config:
      - port: 1/1/21
        admin_state: enable
      - port: 1/1/22
      - port: 1/1/24
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# spb isis interface port 1/1/22 metric 10
# spb isis interface port 1/1/24
# no spb isis interface port 1/1/23
# no spb isis interface linkagg 41

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_spb_interfaces:
    config:
      - port: 1/1/1
      - agg_id: 10
        metric: 100
    state: rendered

# Value returned as rendered
# --------------------------
# - spb isis interface port 1/1/1
# - spb isis interface linkagg 10 metric 100

- name: Convert configuration lines into structured data
  ale.aos8.aos8_spb_interfaces:
    running_config: |
      spb isis interface port 1/1/1-2
      spb isis interface port 1/1/3 metric 100 admin-state disable
    state: parsed

# Value returned as parsed
# ------------------------
# - port: 1/1/1
# - port: 1/1/2
# - port: 1/1/3
#   metric: 100
#   admin_state: disable

- name: Remove SPB from a link
  ale.aos8.aos8_spb_interfaces:
    config:
      - port: 1/1/24
    state: deleted

# Commands sent to the switch
# ---------------------------
# no spb isis interface port 1/1/24

- name: Remove SPB from every link
  ale.aos8.aos8_spb_interfaces:
    state: deleted

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no spb isis interface port 1/1/21
# no spb isis interface port 1/1/22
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
    - spb isis interface port 1/1/21
    - spb isis interface port 1/1/22
    - spb isis interface port 1/1/23
    - spb isis interface linkagg 41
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
    - port: 1/1/2
    - port: 1/1/3
      metric: 100
      admin_state: disable
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - spb isis interface port 1/1/1
    - spb isis interface linkagg 10 metric 100
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.spb_interfaces.spb_interfaces import (
    SpbInterfacesArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.spb_interfaces.spb_interfaces import (
    SpbInterfaces,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=SpbInterfacesArgs.argument_spec,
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

    result = SpbInterfaces(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
