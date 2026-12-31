#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_service_vpls
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_service_vpls
short_description: Resource module to configure VPLS services
description:
  - This module creates, changes and removes VPLS services on Alcatel-Lucent Enterprise OmniSwitch devices
    running AOS 8.
version_added: 1.2.0
author:
  - Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The VPLS identifier, the signaling, the VE identifier and the MTU of a service cannot change. Remove
    the service first.
  - AOS refuses to remove a service that has access points.
options:
  config:
    description:
      - A list of services.
    type: list
    elements: dict
    suboptions:
      service_id:
        description:
          - Number of the service, from 1 to 32767.
        type: int
        required: true
      vpls_id:
        description:
          - VPLS identifier, from 1 to 2147483647. It is needed to create a service.
        type: int
      signaling:
        description:
          - Protocol that builds the pseudowires. It is needed to create a service.
        type: str
        choices:
          - ldp
          - bgp
      ve_id:
        description:
          - VPLS edge identifier, from 1 to 1000. It is needed when O(config[].signaling=bgp).
        type: int
      service_mtu:
        description:
          - Largest frame of the service, in bytes, from 64 to 9198. The default value is V(1500).
        type: int
      description:
        description:
          - Description of the service.
        type: str
      stats:
        description:
          - Statistics of the service. The default value is V(disable).
        type: str
        choices:
          - enable
          - disable
      admin_state:
        description:
          - Administrative state. The default value is V(enable).
        type: str
        choices:
          - enable
          - disable
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot svcmgr) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) makes each given entry match the task exactly. Attributes that are left out go back
        to their default value.
      - C(overridden) makes the whole resource match the task. VPLS services found on the switch that
        are not in the task are removed. Services of another type stay.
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
- name: Create VPLS services
  ale.aos8.aos8_service_vpls:
    config:
      - service_id: 1310
        vpls_id: 1310
        signaling: ldp
      - service_id: 1311
        vpls_id: 1311
        signaling: bgp
        ve_id: 5
        description: site b
        stats: enable
        admin_state: disable
    state: merged

# Commands sent to the switch
# ---------------------------
# service 1310 vpls vplsid 1310 signaling ldp
# service 1311 vpls vplsid 1311 signaling bgp ve-id 5 description "site b" stats enable admin-state disable

- name: Change a service and create another one
  ale.aos8.aos8_service_vpls:
    config:
      - service_id: 1311
        admin_state: enable
      - service_id: 1312
        vpls_id: 1312
        signaling: ldp
        service_mtu: 9000
    state: merged

# Commands sent to the switch
# ---------------------------
# service 1311 admin-state enable
# service 1312 vpls vplsid 1312 signaling ldp service-mtu 9000

- name: Read the services from the switch
  ale.aos8.aos8_service_vpls:
    state: gathered

- name: Make a service match the task exactly (the options left out go back to their default value)
  ale.aos8.aos8_service_vpls:
    config:
      - service_id: 1311
        vpls_id: 1311
        signaling: bgp
        ve_id: 5
    state: replaced

# Commands sent to the switch
# ---------------------------
# no service 1311 description
# service 1311 stats disable

- name: Keep only one service (every other VPLS service is removed)
  ale.aos8.aos8_service_vpls:
    config:
      - service_id: 1310
        vpls_id: 1310
        signaling: ldp
        description: site a
        stats: disable
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no service 1311
# no service 1312
# service 1310 description "site a"

- name: Show the command without connecting to the switch
  ale.aos8.aos8_service_vpls:
    config:
      - service_id: 20
        vpls_id: 20
        signaling: ldp
        service_mtu: 9000
    state: rendered

# Value returned as rendered
# --------------------------
# - service 20 vpls vplsid 20 signaling ldp service-mtu 9000

- name: Convert configuration lines into structured data
  ale.aos8.aos8_service_vpls:
    running_config: |
      service 171 vpls vplsid 171 signaling bgp ve-id 5 description "vpls b" admin-state disable
    state: parsed

# Value returned as parsed
# ------------------------
# - service_id: 171
#   vpls_id: 171
#   signaling: bgp
#   ve_id: 5
#   description: vpls b
#   admin_state: disable

- name: Remove a service
  ale.aos8.aos8_service_vpls:
    config:
      - service_id: 1310
    state: deleted

# Commands sent to the switch
# ---------------------------
# no service 1310

- name: Remove every VPLS service
  ale.aos8.aos8_service_vpls:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no service 1311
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
    - service 1310 vpls vplsid 1310 signaling ldp
    - service 1311 vpls vplsid 1311 signaling bgp ve-id 5 description "site b" stats enable admin-state
      disable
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
    - service_id: 171
      vpls_id: 171
      signaling: bgp
      ve_id: 5
      description: vpls b
      admin_state: disable
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - service 20 vpls vplsid 20 signaling ldp service-mtu 9000
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_vpls.service_vpls import (
    ServiceVplsArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service_vpls.service_vpls import (
    ServiceVpls,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=ServiceVplsArgs.argument_spec,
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

    result = ServiceVpls(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
