#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_ip_load_ospf
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_ip_load_ospf
short_description: Resource module to load OSPF
description:
  - This module loads OSPF in a VRF on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8. OSPF
    must be loaded before it is configured.
version_added: 1.2.0
author:
  - Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - AOS cannot unload OSPF, so this module has no C(deleted) state. Only removing a VRF unloads the
    OSPF of this VRF.
options:
  config:
    description:
      - The VRF in which OSPF is loaded.
    type: dict
    suboptions:
      enabled:
        description:
          - Loads OSPF. With V(false), the module fails when OSPF is already loaded, because AOS cannot
            unload it.
        type: bool
        default: true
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
      - C(replaced) does the same as C(merged).
      - C(overridden) does the same as C(merged).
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
      - gathered
      - rendered
      - parsed
    default: merged
"""

EXAMPLES = r"""
- name: Load OSPF in the default VRF
  ale.aos8.aos8_ip_load_ospf:
    config:
      enabled: true
    state: merged

# Commands sent to the switch
# ---------------------------
# ip load ospf

- name: Load OSPF in a VRF
  ale.aos8.aos8_ip_load_ospf:
    config:
      vrf_name: RED
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED ip load ospf

- name: Load OSPF in a VRF, replaced state
  ale.aos8.aos8_ip_load_ospf:
    config:
      vrf_name: BLUE
      enabled: true
    state: replaced

# Commands sent to the switch
# ---------------------------
# vrf BLUE ip load ospf

- name: Load OSPF in a VRF, overridden state
  ale.aos8.aos8_ip_load_ospf:
    config:
      vrf_name: RED
    state: overridden

# No command is sent: the switch already matches the task

- name: Read whether OSPF is loaded in the default VRF
  ale.aos8.aos8_ip_load_ospf:
    state: gathered

- name: Read whether OSPF is loaded in a VRF
  ale.aos8.aos8_ip_load_ospf:
    config:
      vrf_name: RED
    state: gathered

- name: Show the command for the default VRF without connecting to the switch
  ale.aos8.aos8_ip_load_ospf:
    config:
      default: true
    state: rendered

# Value returned as rendered
# --------------------------
# - ip load ospf

- name: Convert configuration lines into structured data
  ale.aos8.aos8_ip_load_ospf:
    running_config: |
      ip load ospf
      vrf RED ip load ospf
    state: parsed

# Value returned as parsed
# ------------------------
# enabled: true
"""

RETURN = r"""
---
before:
  description: The configuration found on the switch before the module ran.
  returned: when O(state) is C(merged) or C(replaced) or C(overridden)
  type: dict
  sample: The configuration in the format of the O(config) option.
after:
  description: The configuration found on the switch after the module ran.
  returned: when the module changed the switch
  type: dict
  sample: The configuration in the format of the O(config) option.
commands:
  description: The commands sent to the switch. In check mode, the commands that would be sent.
  returned: when O(state) is C(merged) or C(replaced) or C(overridden)
  type: list
  elements: str
  sample:
    - vrf RED ip load ospf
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
    enabled: true
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - ip load ospf
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_load_ospf.ip_load_ospf import (
    IpLoadOspfArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.ip_load_ospf.ip_load_ospf import (
    IpLoadOspf,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IpLoadOspfArgs.argument_spec,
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

    result = IpLoadOspf(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
