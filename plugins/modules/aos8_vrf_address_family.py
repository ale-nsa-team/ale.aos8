#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_vrf_address_family
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_vrf_address_family
short_description: Resource module to configure the import and export of routes of a VRF
description:
  - This module manages the routes that a VRF exports to the other VRFs and imports from them, from
    EVPN instances and from SPB services, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS
    8.
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The VRF must exist. M(ale.aos8.aos8_vrf) creates it.
  - AOS cannot change an import or an export. The module removes it and creates it again.
  - The route maps must exist, in the VRF that imports or exports the routes. M(ale.aos8.aos8_route_maps)
    creates them.
options:
  config:
    description:
      - A list of VRFs.
    type: list
    elements: dict
    suboptions:
      name:
        description:
          - Name of the VRF. V(default) is the default VRF.
        type: str
        required: true
      address_families:
        description:
          - The address families of the VRF.
        type: list
        elements: dict
        suboptions:
          afi:
            description:
              - Address family.
            type: str
            choices:
              - ipv4
            default: ipv4
          distance:
            description:
              - Preference of the imported routes, from 1 to 255. The route with the lowest preference
                is used. The default value is V(210). It applies to every imported route of the VRF,
                and to no other route.
            type: int
          export:
            description:
              - The routes that the VRF exports. A VRF has one export.
            type: dict
            suboptions:
              route_map:
                description:
                  - Name of the route map that filters the routes. Every route is taken when it is left
                    out.
                type: str
              to_all_vrfs:
                description:
                  - Exports the routes directly to every other VRF, without an import there.
                type: bool
          import:
            description:
              - Where the VRF imports routes from. Each entry has one of O(config[].address_families[].import[].vrf),
                O(config[].address_families[].import[].evi) and O(config[].address_families[].import[].isid).
            type: list
            elements: dict
            suboptions:
              vrf:
                description:
                  - Name of the source VRF. V(default) is the default VRF.
                type: str
              evi:
                description:
                  - EVPN instance.
                type: int
              isid:
                description:
                  - SPB service.
                type: int
              route_map:
                description:
                  - Name of the route map that filters the routes. Every route is taken when it is left
                    out.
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
      - C(replaced) makes each given VRF match the task exactly. Its other imports, and its export when
        it is left out, are removed. The distance goes back to its default value when it is left out.
      - C(overridden) does the same, and removes the imports and the exports of the VRFs that are not
        in the task.
      - C(deleted) removes the imports and the export of the given VRFs, and puts the distance back
        to its default value. Without O(config), this is done for every VRF.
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
- name: Export the routes of a VRF and import them in another one
  ale.aos8.aos8_vrf_address_family:
    config:
      - name: RED
        address_families:
          - afi: ipv4
            export:
              to_all_vrfs: false
      - name: BLUE
        address_families:
          - afi: ipv4
            import:
              - vrf: RED
              - evi: 5000
                route_map: R1
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED ip export all-routes
# vrf BLUE ip import vrf RED all-routes
# vrf BLUE ip import evi 5000 route-map R1

- name: Add imports to a VRF that has some
  ale.aos8.aos8_vrf_address_family:
    config:
      - name: BLUE
        address_families:
          - afi: ipv4
            import:
              - vrf: RED
              - isid: 1500
      - name: default
        address_families:
          - afi: ipv4
            import:
              - vrf: RED
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf BLUE ip import isid 1500 all-routes
# ip import vrf RED all-routes

- name: Filter an export with a route map (it is created again)
  ale.aos8.aos8_vrf_address_family:
    config:
      - name: RED
        address_families:
          - afi: ipv4
            export:
              route_map: R1
              to_all_vrfs: true
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED no ip export
# vrf RED ip export to-all-vrfs route-map R1

- name: Prefer the imported routes to the ones of OSPF
  ale.aos8.aos8_vrf_address_family:
    config:
      - name: BLUE
        address_families:
          - afi: ipv4
            distance: 100
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf BLUE ip route-pref import 100

- name: Read the imports and the exports from the switch
  ale.aos8.aos8_vrf_address_family:
    state: gathered

- name: Make a VRF match the task exactly (its other imports are removed)
  ale.aos8.aos8_vrf_address_family:
    config:
      - name: BLUE
        address_families:
          - afi: ipv4
            import:
              - vrf: RED
    state: replaced

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# vrf BLUE no ip import evi 5000
# vrf BLUE no ip import isid 1500
# vrf BLUE ip route-pref import 210

- name: Keep only this configuration, in every VRF
  ale.aos8.aos8_vrf_address_family:
    config:
      - name: RED
        address_families:
          - afi: ipv4
            export: {}
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# vrf BLUE no ip import vrf RED
# no ip import vrf RED
# vrf RED no ip export
# vrf RED ip export all-routes

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_vrf_address_family:
    config:
      - name: GREEN
        address_families:
          - afi: ipv4
            export: {}
            import:
              - vrf: default
                route_map: R2
    state: rendered

# Value returned as rendered
# --------------------------
# - vrf GREEN ip export all-routes
# - vrf GREEN ip import vrf default route-map R2

- name: Convert configuration lines into structured data
  ale.aos8.aos8_vrf_address_family:
    running_config: |
      vrf RED ip export all-routes
      vrf BLUE ip import vrf RED route-map "R1"
    state: parsed

# Value returned as parsed
# ------------------------
# - name: RED
#   address_families:
#     - afi: ipv4
#       export:
#         to_all_vrfs: false
# - name: BLUE
#   address_families:
#     - afi: ipv4
#       import:
#         - vrf: RED
#           route_map: R1

- name: Remove the imports and the export of a VRF
  ale.aos8.aos8_vrf_address_family:
    config:
      - name: RED
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf RED no ip export

- name: Remove every import and export
  ale.aos8.aos8_vrf_address_family:
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf BLUE no ip import isid 1500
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
    - vrf BLUE ip import vrf RED all-routes
    - vrf BLUE ip import evi 5000 route-map R1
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
    - name: RED
      address_families:
        - afi: ipv4
          export:
            to_all_vrfs: false
    - name: BLUE
      address_families:
        - afi: ipv4
          import:
            - vrf: RED
              route_map: R1
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vrf GREEN ip export all-routes
    - vrf GREEN ip import vrf default route-map R2
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.vrf_address_family.vrf_address_family import (
    VrfAddressFamilyArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.vrf_address_family.vrf_address_family import (
    VrfAddressFamily,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=VrfAddressFamilyArgs.argument_spec,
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

    result = VrfAddressFamily(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
