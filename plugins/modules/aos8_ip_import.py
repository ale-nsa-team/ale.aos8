#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_ip_import
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_ip_import
short_description: Resource module to configure the import of routes
description:
  - This module manages the routes that a VRF imports from the global route table on Alcatel-Lucent
    Enterprise OmniSwitch devices running AOS 8. The routes come from another VRF, an EVPN instance
    or an SPB service.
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
  - The source VRF exports its routes with M(ale.aos8.aos8_ip_export).
  - AOS cannot change an import. The module removes it and creates it again.
  - The route map must exist in the destination VRF.
options:
  config:
    description:
      - A list of imports.
    type: list
    elements: dict
    suboptions:
      dest_vrf_name:
        description:
          - Name of the VRF that receives the routes. The default VRF is used when it is left out.
        type: str
      source_type:
        description:
          - Where the routes come from.
        type: str
        choices:
          - vrf
          - isid
          - evi
        required: true
      src_vrf_name:
        description:
          - Name of the source VRF. It is needed when O(config[].source_type=vrf), unless O(config[].src_vrf_default)
            is V(true).
        type: str
      src_vrf_default:
        description:
          - Imports the routes of the default VRF.
        type: bool
      isid:
        description:
          - SPB service. It is needed when O(config[].source_type=isid).
        type: int
      evi:
        description:
          - EVPN instance. It is needed when O(config[].source_type=evi).
        type: int
      all_routes:
        description:
          - Imports every route. Either this option or O(config[].route_map) is needed, except with
            O(state=deleted).
        type: bool
      route_map:
        description:
          - Name of the route map that filters the routes. Mutually exclusive with O(config[].all_routes).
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
      - C(overridden) makes the whole resource match the task. Imports found on the switch that are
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
- name: Import every route of another VRF and of an EVPN instance
  ale.aos8.aos8_ip_import:
    config:
      - source_type: vrf
        src_vrf_name: RED
        all_routes: true
      - source_type: evi
        evi: 5000
        dest_vrf_name: BLUE
        all_routes: true
    state: merged

# Commands sent to the switch
# ---------------------------
# ip import vrf RED all-routes
# vrf BLUE ip import evi 5000 all-routes

- name: Give an existing import and new ones in the same list
  ale.aos8.aos8_ip_import:
    config:
      - source_type: vrf
        src_vrf_name: RED
        all_routes: true
      - source_type: isid
        isid: 1500
        all_routes: true
      - source_type: vrf
        src_vrf_default: true
        dest_vrf_name: RED
        all_routes: true
    state: merged

# Commands sent to the switch
# ---------------------------
# ip import isid 1500 all-routes
# vrf RED ip import vrf default all-routes

- name: Filter an import with a route map (it is created again)
  ale.aos8.aos8_ip_import:
    config:
      - source_type: vrf
        src_vrf_name: RED
        route_map: R1
    state: replaced

# Commands sent to the switch
# ---------------------------
# no ip import vrf RED
# ip import vrf RED route-map R1

- name: Read the imports from the switch
  ale.aos8.aos8_ip_import:
    state: gathered

- name: Keep only one import (every other one is removed)
  ale.aos8.aos8_ip_import:
    config:
      - source_type: vrf
        src_vrf_name: RED
        all_routes: true
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no ip import isid 1500
# vrf BLUE no ip import evi 5000
# vrf RED no ip import vrf default
# ip import vrf RED all-routes

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_ip_import:
    config:
      - source_type: vrf
        src_vrf_name: GREEN
        route_map: ONLY-LOOPBACKS
    state: rendered

# Value returned as rendered
# --------------------------
# - ip import vrf GREEN route-map ONLY-LOOPBACKS

- name: Convert configuration lines into structured data
  ale.aos8.aos8_ip_import:
    running_config: |
      ip import evi 50 all-routes
      vrf RED ip import vrf default all-routes
    state: parsed

# Value returned as parsed
# ------------------------
# - source_type: evi
#   evi: 50
#   all_routes: true
# - source_type: vrf
#   src_vrf_default: true
#   dest_vrf_name: RED
#   all_routes: true

- name: Remove an import
  ale.aos8.aos8_ip_import:
    config:
      - source_type: vrf
        src_vrf_name: RED
    state: deleted

# Commands sent to the switch
# ---------------------------
# no ip import vrf RED

- name: Remove every import
  ale.aos8.aos8_ip_import:
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf BLUE no ip import vrf RED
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
    - ip import vrf RED all-routes
    - vrf BLUE ip import evi 5000 all-routes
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
    - source_type: evi
      evi: 50
      all_routes: true
    - source_type: vrf
      src_vrf_default: true
      dest_vrf_name: RED
      all_routes: true
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - ip import vrf GREEN route-map ONLY-LOOPBACKS
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_import.ip_import import (
    IpImportArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.ip_import.ip_import import (
    IpImport,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IpImportArgs.argument_spec,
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

    result = IpImport(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
