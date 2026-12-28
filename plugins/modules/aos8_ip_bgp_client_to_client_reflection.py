#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_ip_bgp_client_to_client_reflection
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_ip_bgp_client_to_client_reflection
short_description: Resource module to configure the BGP route reflection
description:
  - This module manages the BGP route reflection of the default VRF on Alcatel-Lucent Enterprise OmniSwitch
    devices running AOS 8.
version_added: 1.2.0
author:
  - Samuel Yip Kah Yean (@samuelyip74)
  - Mathias Guillemot (@mathias-gt)
notes:
  - This module manages one setting. In new playbooks, prefer M(ale.aos8.aos8_bgp_global), which manages
    the whole configuration.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - BGP must be loaded. M(ale.aos8.aos8_ip_load_bgp) loads it.
  - AOS refuses the change while BGP is enabled. Disable it first with M(ale.aos8.aos8_ip_bgp_admin_state).
    The module does not do it, because it stops every BGP session.
  - The clients are set with M(ale.aos8.aos8_ip_bgp_neighbor_route_reflector_client).
  - Turning route reflection off removes the cluster ID.
options:
  config:
    description:
      - The BGP route reflection.
    type: dict
    suboptions:
      enabled:
        description:
          - Makes the switch a route reflector.
        type: bool
        default: true
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot bgp) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) does the same as C(merged).
      - C(overridden) does the same as C(merged).
      - C(deleted) removes the setting. O(config) is not needed.
      - C(gathered) reads the configuration of the default VRF from the switch and returns it as RV(gathered).
        Nothing is changed.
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
- name: Set the BGP route reflection
  ale.aos8.aos8_ip_bgp_client_to_client_reflection:
    config:
      enabled: true
    state: merged

# Commands sent to the switch
# ---------------------------
# ip bgp client-to-client reflection

- name: Turn it off with the option, replaced state
  ale.aos8.aos8_ip_bgp_client_to_client_reflection:
    config:
      enabled: false
    state: replaced

# Commands sent to the switch
# ---------------------------
# no ip bgp client-to-client reflection

- name: Turn it on again, overridden state
  ale.aos8.aos8_ip_bgp_client_to_client_reflection:
    config:
      enabled: true
    state: overridden

# Commands sent to the switch
# ---------------------------
# ip bgp client-to-client reflection

- name: Read the BGP route reflection from the switch
  ale.aos8.aos8_ip_bgp_client_to_client_reflection:
    state: gathered

- name: Remove it
  ale.aos8.aos8_ip_bgp_client_to_client_reflection:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no ip bgp client-to-client reflection

- name: Show the command without connecting to the switch
  ale.aos8.aos8_ip_bgp_client_to_client_reflection:
    config:
      enabled: true
    state: rendered

# Value returned as rendered
# --------------------------
# - ip bgp client-to-client reflection

- name: Convert configuration lines into structured data
  ale.aos8.aos8_ip_bgp_client_to_client_reflection:
    running_config: |
      ip load bgp
      ip bgp client-to-client reflection
      vrf RED ip bgp client-to-client reflection
    state: parsed

# Value returned as parsed
# ------------------------
# enabled: true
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
    - ip bgp client-to-client reflection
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
    - ip bgp client-to-client reflection
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_bgp_client_to_client_reflection.ip_bgp_client_to_client_reflection import (
    IpBgpClientToClientReflectionArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.ip_bgp_client_to_client_reflection.ip_bgp_client_to_client_reflection import (
    IpBgpClientToClientReflection,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IpBgpClientToClientReflectionArgs.argument_spec,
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

    result = IpBgpClientToClientReflection(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
