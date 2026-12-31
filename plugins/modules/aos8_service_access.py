#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_service_access
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_service_access
short_description: Resource module to configure service access ports
description:
  - This module configures the ports and link aggregates that connect devices to the services, with
    their EVPN Ethernet segment, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - ALE Engineering Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - AOS enables the VLAN translation of the port by itself when an EVPN service gets an access point
    on it.
  - AOS keeps the identifier and the mode of an Ethernet segment, even after it is disabled. To change
    one of them, remove the access port first.
  - AOS refuses to remove an access port that has access points. M(ale.aos8.aos8_service_sap) removes
    them.
options:
  config:
    description:
      - A list of ports and link aggregates.
    type: list
    elements: dict
    suboptions:
      port:
        description:
          - Port, or range of ports, for example V(1/1/5) or V(1/1/5-8). Mutually exclusive with O(config[].agg_id).
        type: str
      agg_id:
        description:
          - Number of the link aggregate. Mutually exclusive with O(config[].port).
        type: int
      agg_id_range_end:
        description:
          - Last number, to configure a range of link aggregates.
        type: int
      hybrid:
        description:
          - Keeps the port usable for VLANs too. The default value is V(disable).
        type: str
        choices:
          - enable
          - disable
      vlan_xlation:
        description:
          - VLAN translation. It must be enabled for an Ethernet segment.
          - With O(state=replaced) and O(state=overridden), it does not change when it is left out.
        type: str
        choices:
          - enable
          - disable
      description:
        description:
          - Description of the port.
        type: str
      evpn_ethernet_segment:
        description:
          - Makes the port an EVPN Ethernet segment. The default value is V(disable). It needs O(config[].vlan_xlation=enable).
            The access ports of an EVPN service need it to be announced to the other switches.
        type: str
        choices:
          - enable
          - disable
      esi:
        description:
          - Identifier of the Ethernet segment, five bytes, for example V(00:00:04:05:06). AOS needs
            it on a static link aggregate, and makes one by itself on the others.
        type: str
      multi_homing:
        description:
          - Mode of the Ethernet segment, for a link aggregate. The default value is V(single-active).
        type: str
        choices:
          - all-active
          - single-active
      es_description:
        description:
          - Description of the Ethernet segment. AOS keeps only one description for a port, so this
            is another name for O(config[].description).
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
      - C(replaced) makes each given entry match the task exactly. Attributes that are left out go back
        to their default value.
      - C(overridden) makes the whole resource match the task. Access ports found on the switch that
        are not in the task are removed.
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
- name: Make access ports, one of them with a description
  ale.aos8.aos8_service_access:
    config:
      - port: 1/1/21
        description: to server
        vlan_xlation: enable
      - port: 1/1/22-23
    state: merged

# Commands sent to the switch
# ---------------------------
# service access port 1/1/21 description "to server" vlan-xlation enable
# service access port 1/1/22
# service access port 1/1/23

- name: Make link aggregates EVPN Ethernet segments
  ale.aos8.aos8_service_access:
    config:
      - agg_id: 41
        vlan_xlation: enable
        evpn_ethernet_segment: enable
        esi: 00:00:04:05:06
        multi_homing: all-active
        es_description: rack 4
      - agg_id: 42
        vlan_xlation: enable
        evpn_ethernet_segment: enable
        esi: 00:00:04:05:07
        multi_homing: single-active
    state: merged

# Commands sent to the switch
# ---------------------------
# service access linkagg 41 description "rack 4" vlan-xlation enable evpn-ethernet-segment enable esi 00:00:04:05:06 multi-homing all-active
# service access linkagg 42 vlan-xlation enable evpn-ethernet-segment enable esi 00:00:04:05:07

- name: Give existing ports in the same list as a change
  ale.aos8.aos8_service_access:
    config:
      - port: 1/1/21
        description: to server
      - port: 1/1/22
        hybrid: enable
      - port: 1/1/23
        evpn_ethernet_segment: enable
        vlan_xlation: enable
    state: merged

# Commands sent to the switch
# ---------------------------
# service access port 1/1/22 hybrid enable
# service access port 1/1/23 vlan-xlation enable evpn-ethernet-segment enable

- name: Read the access ports from the switch
  ale.aos8.aos8_service_access:
    state: gathered

- name: Make ports match the task exactly (the options left out go back to their default value)
  ale.aos8.aos8_service_access:
    config:
      - port: 1/1/21
      - port: 1/1/22
        hybrid: disable
      - port: 1/1/23
        evpn_ethernet_segment: disable
        vlan_xlation: disable
    state: replaced

# Commands sent to the switch
# ---------------------------
# service access port 1/1/21 no description
# service access port 1/1/22 hybrid disable
# service access port 1/1/23 evpn-ethernet-segment disable
# service access port 1/1/23 vlan-xlation disable

- name: Keep only one access port (every other one is removed)
  ale.aos8.aos8_service_access:
    config:
      - port: 1/1/21
        description: server
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no service access port 1/1/22
# no service access port 1/1/23
# no service access linkagg 41
# no service access linkagg 42
# service access port 1/1/21 description "server"

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_service_access:
    config:
      - agg_id: 10
        agg_id_range_end: 11
        description: to rack 5
    state: rendered

# Value returned as rendered
# --------------------------
# - service access linkagg 10 description "to rack 5"
# - service access linkagg 11 description "to rack 5"

- name: Convert configuration lines into structured data
  ale.aos8.aos8_service_access:
    running_config: "service access port 1/1/5 hybrid enable \nservice access linkagg 10 vlan-xlation\
      \ enable evpn-ethernet-segment enable multi-homing all-active description \"ten\"\n"
    state: parsed

# Value returned as parsed
# ------------------------
# - port: 1/1/5
#   hybrid: enable
# - agg_id: 10
#   vlan_xlation: enable
#   evpn_ethernet_segment: enable
#   multi_homing: all-active
#   description: ten

- name: Remove an access port
  ale.aos8.aos8_service_access:
    config:
      - port: 1/1/21
    state: deleted

# Commands sent to the switch
# ---------------------------
# no service access port 1/1/21

- name: Remove every access port
  ale.aos8.aos8_service_access:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no service access port 1/1/22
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
    - service access port 1/1/21 description "to server" vlan-xlation enable
    - service access port 1/1/22
    - service access port 1/1/23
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
    - port: 1/1/5
      hybrid: enable
    - agg_id: 10
      vlan_xlation: enable
      evpn_ethernet_segment: enable
      multi_homing: all-active
      description: ten
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - service access linkagg 10 description "to rack 5"
    - service access linkagg 11 description "to rack 5"
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_access.service_access import (
    ServiceAccessArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service_access.service_access import (
    ServiceAccess,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=ServiceAccessArgs.argument_spec,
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

    result = ServiceAccess(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
