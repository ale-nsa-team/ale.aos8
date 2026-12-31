#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_service_sap
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_service_sap
short_description: Resource module to configure service access points
description:
  - This module configures service access points (SAP) on Alcatel-Lucent Enterprise OmniSwitch devices
    running AOS 8. A SAP maps the traffic of an access port to a service.
version_added: 1.2.0
author:
  - ALE AOS8 Development Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The service must exist, and the port must be an access port. M(ale.aos8.aos8_service_access) makes
    one.
  - The access port of an EVPN service must be an Ethernet segment for the service to be announced to
    the other switches. M(ale.aos8.aos8_service_access) makes one with C(vlan_xlation=enable) and C(evpn_ethernet_segment=enable).
    This module gives a warning when the port is not one.
  - AOS does not have statistics for the SAPs of a VXLAN service.
  - O(config[].tcp_mss) depends on the model of the switch. It was not tested.
options:
  config:
    description:
      - A list of service access points.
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
      port:
        description:
          - Access port, or range of ports, for example V(1/1/5) or V(1/1/5-8). Mutually exclusive with
            O(config[].linkagg).
        type: str
      linkagg:
        description:
          - Link aggregate. Mutually exclusive with O(config[].port).
        type: dict
        suboptions:
          agg_id:
            description:
              - Number of the link aggregate.
            type: int
            required: true
          agg_id2:
            description:
              - Last number, for a range of link aggregates.
            type: int
      sap_id:
        description:
          - The traffic of the port that goes to the service. The default value is V(0), the traffic
            without a tag.
          - The other values are a VLAN such as V(10), a range such as V(30-32), an outer and an inner
            VLAN such as V(20.30), and V(all). A colon in front is accepted.
        type: str
      description:
        description:
          - Description of the SAP.
        type: str
      tcp_mss:
        description:
          - Largest TCP segment.
        type: dict
        suboptions:
          overlay_profile:
            description:
              - The value for an overlay network, V(spb) for 1380 bytes or V(ethernet) for 1402 bytes.
                Mutually exclusive with O(config[].tcp_mss.num).
            type: str
            choices:
              - spb
              - ethernet
          num:
            description:
              - The value in bytes, from 500 to 1410.
            type: int
      trusted:
        description:
          - Keeps the priority of the frames, or replaces it by O(config[].priority). The default value
            is V(trusted).
        type: str
        choices:
          - trusted
          - un-trusted
      priority:
        description:
          - Priority of the frames, from 0 to 7, when O(config[].trusted=un-trusted). The default value
            is 0.
        type: int
      stats:
        description:
          - Statistics of the SAP. The default value is V(disable).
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
      - C(overridden) makes the whole resource match the task. SAPs found on the switch that are not
        in the task are removed, in every VRF and for every type of service.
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
- name: Map the traffic of access ports to EVPN services
  ale.aos8.aos8_service_sap:
    config:
      - service_id: 1300
        vrf: RED
        port: 1/1/21
        sap_id: '10'
        description: server 1
      - service_id: 1301
        vrf: RED
        sap_id: '20'
        linkagg:
          agg_id: 41
      - service_id: 1301
        vrf: RED
        port: 1/1/21-22
        sap_id: :20
        admin_state: disable
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 sap port 1/1/21:10 description "server 1"
# vrf RED service 1301 sap linkagg 41:20
# vrf RED service 1301 sap port 1/1/21:20 admin-state disable
# vrf RED service 1301 sap port 1/1/22:20 admin-state disable

- name: Use the other forms of a SAP
  ale.aos8.aos8_service_sap:
    config:
      - service_id: 1300
        port: 1/1/21
        sap_id: 30-32
      - service_id: 1300
        port: 1/1/21
        sap_id: '20.30'
      - service_id: 1300
        port: 1/1/21
      - service_id: 1310
        port: 1/1/22
        sap_id: '40'
        vrf: default
        stats: enable
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 sap port 1/1/21:30-32
# vrf RED service 1300 sap port 1/1/21:20.30
# vrf RED service 1300 sap port 1/1/21:0
# service 1310 sap port 1/1/22:40 stats enable

- name: Change the options of a SAP and enable another one
  ale.aos8.aos8_service_sap:
    config:
      - service_id: 1300
        port: 1/1/21
        sap_id: '10'
        trusted: un-trusted
        priority: 5
      - service_id: 1301
        port: 1/1/22
        sap_id: '20'
        admin_state: enable
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 sap port 1/1/21:10 un-trusted 5
# vrf RED service 1301 sap port 1/1/22:20 admin-state enable

- name: Read the SAPs from the switch
  ale.aos8.aos8_service_sap:
    state: gathered

- name: Make a SAP match the task exactly (the options left out go back to their default value)
  ale.aos8.aos8_service_sap:
    config:
      - service_id: 1300
        vrf: RED
        port: 1/1/21
        sap_id: '10'
        trusted: trusted
    state: replaced

# Commands sent to the switch
# ---------------------------
# vrf RED no service 1300 sap port 1/1/21:10 description
# vrf RED service 1300 sap port 1/1/21:10 trusted

- name: Keep only one SAP (every other one is removed)
  ale.aos8.aos8_service_sap:
    config:
      - service_id: 1301
        vrf: RED
        stats: disable
        linkagg:
          agg_id: 41
        sap_id: '20'
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# vrf RED no service 1300 sap port 1/1/21:10
# vrf RED no service 1300 sap port 1/1/21:20.30
# no service 1310 sap port 1/1/22:40

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_service_sap:
    config:
      - service_id: 100
        vrf: BLUE
        linkagg:
          agg_id: 10
          agg_id2: 11
        sap_id: all
        tcp_mss:
          num: 1300
      - service_id: 200
        port: 1/1/5
        tcp_mss:
          overlay_profile: ethernet
    state: rendered

# Value returned as rendered
# --------------------------
# - vrf BLUE service 100 sap linkagg 10:all tcp-mss 1300
# - vrf BLUE service 100 sap linkagg 11:all tcp-mss 1300
# - service 200 sap port 1/1/5:0 tcp-mss overlay-profile ethernet

- name: Convert configuration lines into structured data
  ale.aos8.aos8_service_sap:
    running_config: |
      vrf RED service 100 sap port 1/1/8:10 un-trusted 6 description "d" admin-state disable
      service 130 sap linkagg 10:all
    state: parsed

# Value returned as parsed
# ------------------------
# - service_id: 100
#   vrf: RED
#   port: 1/1/8
#   sap_id: '10'
#   description: d
#   trusted: un-trusted
#   priority: 6
#   admin_state: disable
# - service_id: 130
#   linkagg:
#     agg_id: 10
#   sap_id: all
#   admin_state: enable

- name: Remove a SAP
  ale.aos8.aos8_service_sap:
    config:
      - service_id: 1301
        linkagg:
          agg_id: 41
        sap_id: '20'
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf RED no service 1301 sap linkagg 41:20

- name: Remove every SAP
  ale.aos8.aos8_service_sap:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no service 1310 sap port 1/1/22:40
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
    - vrf RED service 1300 sap port 1/1/21:10 description "server 1"
    - vrf RED service 1301 sap linkagg 41:20
    - vrf RED service 1301 sap port 1/1/21:20 admin-state disable
    - vrf RED service 1301 sap port 1/1/22:20 admin-state disable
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
    - service_id: 100
      vrf: RED
      port: 1/1/8
      sap_id: '10'
      description: d
      trusted: un-trusted
      priority: 6
      admin_state: disable
    - service_id: 130
      linkagg:
        agg_id: 10
      sap_id: all
      admin_state: enable
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vrf BLUE service 100 sap linkagg 10:all tcp-mss 1300
    - vrf BLUE service 100 sap linkagg 11:all tcp-mss 1300
    - service 200 sap port 1/1/5:0 tcp-mss overlay-profile ethernet
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_sap.service_sap import (
    ServiceSapArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service_sap.service_sap import (
    ServiceSap,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=ServiceSapArgs.argument_spec,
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

    result = ServiceSap(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
