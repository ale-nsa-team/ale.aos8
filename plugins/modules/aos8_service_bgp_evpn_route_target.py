#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_service_bgp_evpn_route_target
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_service_bgp_evpn_route_target
short_description: Resource module to configure the route targets of an EVPN service
description:
  - This module manages the route targets of EVPN services on Alcatel-Lucent Enterprise OmniSwitch devices
    running AOS 8.
version_added: 1.2.0
author:
  - Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - In new playbooks, prefer M(ale.aos8.aos8_service_vxlan), which has the options of several modules
    in one.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - AOS refuses this change while the service is enabled. The module disables the service, makes the
    change and enables it again.
  - A service has up to four import and four export route targets.
options:
  config:
    description:
      - A list of EVPN services.
    type: list
    elements: dict
    suboptions:
      vrf:
        description:
          - Name of the VRF of the service. The module reads it from the switch, so it is only checked.
        type: str
      service_id:
        description:
          - Number of the service.
        type: int
        required: true
      route_target_mode:
        description:
          - V(auto) removes the route targets, and AOS makes one from the service. V(manual) uses the
            ones in O(config[].route_targets).
          - When it is left out, it is V(manual) if O(config[].route_targets) is given, else V(auto).
          - With O(state=merged), V(manual) without O(config[].route_targets) keeps the route targets
            of the service.
        type: str
        choices:
          - auto
          - manual
      route_targets:
        description:
          - The route targets. With O(state=merged), the ones already on the switch stay.
        type: list
        elements: dict
        suboptions:
          direction:
            description:
              - Use of the route target.
            type: str
            required: true
            choices:
              - both
              - import
              - export
          value:
            description:
              - The route target, for example V(65001:100) or V(1.1.1.2:100).
            type: str
            required: true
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
      - C(overridden) makes the whole resource match the task. The services that are not in the task
        go back to V(auto), in every VRF.
      - C(deleted) puts the given services back to V(auto). Without O(config), this is done for every
        EVPN service.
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
- name: Set the route targets of two services
  ale.aos8.aos8_service_bgp_evpn_route_target:
    config:
      - service_id: 1300
        vrf: RED
        route_target_mode: manual
        route_targets:
          - direction: both
            value: 65001:1300
      - service_id: 1301
        vrf: RED
        route_targets:
          - direction: import
            value: '65001:1'
          - direction: export
            value: 1.1.1.2:2
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 admin-state disable
# vrf RED service 1300 bgp-evpn route-target both 65001:1300
# vrf RED service 1300 admin-state enable
# vrf RED service 1301 admin-state disable
# vrf RED service 1301 bgp-evpn route-target import 65001:1
# vrf RED service 1301 bgp-evpn route-target export 1.1.1.2:2
# vrf RED service 1301 admin-state enable

- name: Add a route target to a service that has one
  ale.aos8.aos8_service_bgp_evpn_route_target:
    config:
      - service_id: 1300
        route_targets:
          - direction: import
            value: '65001:9'
      - service_id: 1301
        route_targets:
          - direction: import
            value: '65001:1'
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 admin-state disable
# vrf RED service 1300 bgp-evpn route-target import 65001:9
# vrf RED service 1300 admin-state enable

- name: Give the manual mode alone (the route targets are kept)
  ale.aos8.aos8_service_bgp_evpn_route_target:
    config:
      - service_id: 1300
        vrf: RED
        route_target_mode: manual
    state: merged

# No command is sent: the switch already matches the task

- name: Read the route targets from the switch
  ale.aos8.aos8_service_bgp_evpn_route_target:
    state: gathered

- name: Make a service match the task exactly (its other route targets are removed)
  ale.aos8.aos8_service_bgp_evpn_route_target:
    config:
      - service_id: 1300
        route_targets:
          - direction: both
            value: '65001:2'
          - direction: import
            value: '65001:9'
    state: replaced

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 admin-state disable
# vrf RED no service 1300 bgp-evpn route-target both 65001:1300
# vrf RED service 1300 bgp-evpn route-target both 65001:2
# vrf RED service 1300 admin-state enable

- name: Keep the route targets of one service (the others go back to automatic)
  ale.aos8.aos8_service_bgp_evpn_route_target:
    config:
      - service_id: 1301
        route_targets:
          - direction: both
            value: '65001:1'
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# vrf RED service 1300 bgp-evpn route-target auto
# vrf RED no service 1301 bgp-evpn route-target import 65001:1
# vrf RED service 1301 bgp-evpn route-target both 65001:1

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_service_bgp_evpn_route_target:
    config:
      - service_id: 100
        vrf: BLUE
        route_targets:
          - direction: both
            value: 65001:100
    state: rendered

# Value returned as rendered
# --------------------------
# - vrf BLUE service 100 bgp-evpn route-target both 65001:100

- name: Convert configuration lines into structured data
  ale.aos8.aos8_service_bgp_evpn_route_target:
    running_config: |
      vrf RED service 110 vxlan vnid 1100 bgp-evpn enable vlan-xlation enable
      vrf RED service 110 bgp-evpn route-target both 65001:100
    state: parsed

# Value returned as parsed
# ------------------------
# - service_id: 110
#   vrf: RED
#   route_target_mode: manual
#   route_targets:
#     - direction: both
#       value: 65001:100

- name: Go back to automatic route targets
  ale.aos8.aos8_service_bgp_evpn_route_target:
    config:
      - service_id: 1301
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf RED service 1301 admin-state disable
# vrf RED service 1301 bgp-evpn route-target auto
# vrf RED service 1301 admin-state enable

- name: Go back to automatic route targets for every service
  ale.aos8.aos8_service_bgp_evpn_route_target:
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf RED service 1302 bgp-evpn route-target auto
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
    - vrf RED service 1300 admin-state disable
    - vrf RED service 1300 bgp-evpn route-target both 65001:1300
    - vrf RED service 1300 admin-state enable
    - vrf RED service 1301 admin-state disable
    - vrf RED service 1301 bgp-evpn route-target import 65001:1
    - vrf RED service 1301 bgp-evpn route-target export 1.1.1.2:2
    - vrf RED service 1301 admin-state enable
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
    - service_id: 110
      vrf: RED
      route_target_mode: manual
      route_targets:
        - direction: both
          value: 65001:100
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vrf BLUE service 100 bgp-evpn route-target both 65001:100
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_bgp_evpn_route_target.service_bgp_evpn_route_target import (
    ServiceBgpEvpnRouteTargetArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service_bgp_evpn_route_target.service_bgp_evpn_route_target import (
    ServiceBgpEvpnRouteTarget,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=ServiceBgpEvpnRouteTargetArgs.argument_spec,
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

    result = ServiceBgpEvpnRouteTarget(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
