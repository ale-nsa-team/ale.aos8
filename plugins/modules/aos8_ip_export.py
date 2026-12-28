#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_ip_export
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_ip_export
short_description: Resource module to configure the export of routes
description:
  - This module manages the routes that a VRF exports to the global route table on Alcatel-Lucent Enterprise
    OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - ALE AOS8 Ansible Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - In new playbooks, prefer M(ale.aos8.aos8_vrf_address_family), which has the options of several modules
    in one.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - A VRF has one export. AOS cannot change it, so the module removes it and creates it again.
  - Another VRF receives the routes with M(ale.aos8.aos8_ip_import), except when they are exported to
    every VRF.
  - The route map must exist in the source VRF.
options:
  config:
    description:
      - A list of exports, one for each VRF at most.
    type: list
    elements: dict
    suboptions:
      vrf_name:
        description:
          - Name of the VRF that exports its routes. The default VRF is used when it is left out.
        type: str
      export_type:
        description:
          - What is exported and to whom. It is needed, except with O(state=deleted).
          - V(all_routes) exports every route, and V(route_map) the ones that the route map permits.
          - V(to_all_vrfs_all_routes) and V(to_all_vrfs_route_map) do the same directly to every other
            VRF.
        type: str
        choices:
          - all_routes
          - route_map
          - to_all_vrfs_all_routes
          - to_all_vrfs_route_map
      route_map:
        description:
          - Name of the route map. It is needed when O(config[].export_type) is V(route_map) or V(to_all_vrfs_route_map).
        type: str
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot ip-routing) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the attributes that are
        given.
      - C(replaced) does the same as C(merged).
      - C(overridden) makes the whole resource match the task. Exports found on the switch that are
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
- name: Export the routes of two VRFs
  ale.aos8.aos8_ip_export:
    config:
      - vrf_name: RED
        export_type: all_routes
      - vrf_name: BLUE
        export_type: to_all_vrfs_all_routes
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED ip export all-routes
# vrf BLUE ip export to-all-vrfs all-routes

- name: Give an existing export and a new one in the same list
  ale.aos8.aos8_ip_export:
    config:
      - vrf_name: RED
        export_type: all_routes
      - export_type: all_routes
    state: merged

# Commands sent to the switch
# ---------------------------
# ip export all-routes

- name: Filter an export with a route map (it is created again)
  ale.aos8.aos8_ip_export:
    config:
      - vrf_name: RED
        export_type: route_map
        route_map: R1
    state: replaced

# Commands sent to the switch
# ---------------------------
# vrf RED no ip export
# vrf RED ip export route-map R1

- name: Export the filtered routes to every VRF
  ale.aos8.aos8_ip_export:
    config:
      - vrf_name: RED
        export_type: to_all_vrfs_route_map
        route_map: R1
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED no ip export
# vrf RED ip export to-all-vrfs route-map R1

- name: Read the exports from the switch
  ale.aos8.aos8_ip_export:
    state: gathered

- name: Keep only one export (every other one is removed)
  ale.aos8.aos8_ip_export:
    config:
      - vrf_name: RED
        export_type: all_routes
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no ip export
# vrf BLUE no ip export
# vrf RED ip export all-routes

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_ip_export:
    config:
      - vrf_name: GREEN
        export_type: all_routes
    state: rendered

# Value returned as rendered
# --------------------------
# - vrf GREEN ip export all-routes

- name: Convert configuration lines into structured data
  ale.aos8.aos8_ip_export:
    running_config: |
      vrf RED ip export route-map "R1"
    state: parsed

# Value returned as parsed
# ------------------------
# - vrf_name: RED
#   export_type: route_map
#   route_map: R1

- name: Remove the export of a VRF
  ale.aos8.aos8_ip_export:
    config:
      - vrf_name: RED
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf RED no ip export

- name: Remove every export
  ale.aos8.aos8_ip_export:
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf BLUE no ip export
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
    - vrf RED ip export all-routes
    - vrf BLUE ip export to-all-vrfs all-routes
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
    - vrf_name: RED
      export_type: route_map
      route_map: R1
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vrf GREEN ip export all-routes
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_export.ip_export import (
    IpExportArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.ip_export.ip_export import (
    IpExport,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IpExportArgs.argument_spec,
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

    result = IpExport(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
