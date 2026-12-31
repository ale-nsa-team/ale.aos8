#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_service_redist_source_vrf
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_service_redist_source_vrf
short_description: Resource module to configure the routes that a fabric service announces
description:
  - This module manages the VRFs whose routes an EVPN fabric service announces, on Alcatel-Lucent Enterprise
    OmniSwitch devices running AOS 8.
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
  - The service must be a fabric service. M(ale.aos8.aos8_service_vxlan) makes one with C(vpn_type=fabric-vpn).
  - The route map must exist in the source VRF.
  - AOS cannot change the route map of an entry. The module removes the entry and creates it again.
  - The service needs an IP interface before a source VRF is removed or gets another route map. The
    module gives a warning when the switch keeps an entry.
  - Remove the entries of a service before the service itself.
options:
  config:
    description:
      - A list of source VRFs, for each service.
    type: list
    elements: dict
    suboptions:
      vrf_name:
        description:
          - Name of the VRF of the service. The module reads it from the switch, so it is only checked.
        type: str
      default:
        description:
          - Accepted for the same form as the other modules. An EVPN service is never in the default
            VRF.
        type: bool
      service_id:
        description:
          - Number of the service.
        type: int
        required: true
      source_vrf:
        description:
          - Name of the VRF whose routes are announced. V(default) is the default VRF. A service always
            announces the routes of its own VRF, so only an entry with a route map is shown for this
            VRF.
        type: str
        required: true
      all_routes:
        description:
          - Announces every route. Either this option or O(config[].route_map) is needed, except with
            O(state=deleted).
        type: bool
      route_map:
        description:
          - Name of the route map that filters the routes. Mutually exclusive with O(config[].all_routes).
        type: str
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
      - C(replaced) does the same as C(merged).
      - C(overridden) makes the whole resource match the task. Entries found on the switch that are
        not in the task are removed, in every VRF.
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
- name: Announce every route of a VRF
  ale.aos8.aos8_service_redist_source_vrf:
    config:
      - service_id: 1301
        source_vrf: BLUE
        vrf_name: RED
        all_routes: true
      - service_id: 1302
        source_vrf: RED
        vrf_name: BLUE
        all_routes: true
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1301 redist source-vrf BLUE all-routes
# vrf BLUE service 1302 redist source-vrf RED all-routes

- name: Give an existing entry and a new one in the same list
  ale.aos8.aos8_service_redist_source_vrf:
    config:
      - service_id: 1301
        source_vrf: BLUE
        all_routes: true
      - service_id: 1301
        source_vrf: RED
        route_map: R1
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1301 redist source-vrf RED route-map R1

- name: Filter the routes with a route map (the entry is created again)
  ale.aos8.aos8_service_redist_source_vrf:
    config:
      - service_id: 1301
        source_vrf: BLUE
        route_map: R1
    state: replaced

# Commands sent to the switch
# ---------------------------
# vrf RED no service 1301 redist source-vrf BLUE
# vrf RED service 1301 redist source-vrf BLUE route-map R1

- name: Read the entries from the switch
  ale.aos8.aos8_service_redist_source_vrf:
    state: gathered

- name: Keep only one entry (every other one is removed)
  ale.aos8.aos8_service_redist_source_vrf:
    config:
      - service_id: 1301
        source_vrf: BLUE
        all_routes: true
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# vrf RED no service 1301 redist source-vrf RED
# vrf BLUE no service 1302 redist source-vrf RED
# vrf RED no service 1301 redist source-vrf BLUE
# vrf RED service 1301 redist source-vrf BLUE all-routes

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_service_redist_source_vrf:
    config:
      - service_id: 100
        source_vrf: default
        vrf_name: BLUE
        all_routes: true
      - service_id: 130
        source_vrf: BLUE
        default: true
        route_map: R1
    state: rendered

# Value returned as rendered
# --------------------------
# - vrf BLUE service 100 redist source-vrf default all-routes
# - service 130 redist source-vrf BLUE route-map R1

- name: Convert configuration lines into structured data
  ale.aos8.aos8_service_redist_source_vrf:
    running_config: |
      vrf RED service 150 redist source-vrf   route-map ROUTEMAP_ALLROUTES
      vrf RED service 150 redist source-vrf EXT  route-map R1
    state: parsed

# Value returned as parsed
# ------------------------
# - service_id: 150
#   source_vrf: default
#   vrf_name: RED
#   all_routes: true
# - service_id: 150
#   source_vrf: EXT
#   vrf_name: RED
#   route_map: R1

- name: Remove an entry
  ale.aos8.aos8_service_redist_source_vrf:
    config:
      - service_id: 1301
        source_vrf: BLUE
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf RED no service 1301 redist source-vrf BLUE

- name: Remove every entry
  ale.aos8.aos8_service_redist_source_vrf:
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf BLUE no service 1302 redist source-vrf RED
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
    - vrf RED service 1301 redist source-vrf BLUE all-routes
    - vrf BLUE service 1302 redist source-vrf RED all-routes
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
    - service_id: 150
      source_vrf: default
      vrf_name: RED
      all_routes: true
    - service_id: 150
      source_vrf: EXT
      vrf_name: RED
      route_map: R1
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vrf BLUE service 100 redist source-vrf default all-routes
    - service 130 redist source-vrf BLUE route-map R1
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_redist_source_vrf.service_redist_source_vrf import (
    ServiceRedistSourceVrfArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service_redist_source_vrf.service_redist_source_vrf import (
    ServiceRedistSourceVrf,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=ServiceRedistSourceVrfArgs.argument_spec,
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

    result = ServiceRedistSourceVrf(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
