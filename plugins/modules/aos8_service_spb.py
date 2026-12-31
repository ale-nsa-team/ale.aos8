#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_service_spb
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_service_spb
short_description: Resource module to configure SPB services
description:
  - This module creates, changes and removes SPB services on Alcatel-Lucent Enterprise OmniSwitch devices
    running AOS 8. A service is a layer 2 network of the SPB fabric, identified by its I-SID.
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The I-SID and the B-VLAN of a service cannot change. Remove the service first.
  - The module disables a service before it removes it, as AOS needs when another switch has the same
    service. It refuses to remove a service that has access points. Remove the IP interface of a service
    before the service.
  - M(ale.aos8.aos8_spb_global) creates the B-VLANs. M(ale.aos8.aos8_service_access) and M(ale.aos8.aos8_service_sap)
    connect the ports to the service, and M(ale.aos8.aos8_l3_interfaces) gives it an IP interface.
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
      isid:
        description:
          - I-SID of the service, from 256 to 16777214. It is the same on every switch. It is needed
            to create a service.
        type: int
      bvlan:
        description:
          - B-VLAN that carries the service. It is needed to create a service.
        type: int
      service_type:
        description:
          - V(e-lan) connects many sites, V(e-line) connects two, and V(e-tree) connects many sites
            that do not all exchange traffic. The default value is V(e-lan).
          - To change to V(e-line), the service needs O(config[].multicast_mode=head-end), O(config[].vlan_xlation=disable)
            and one access point at most.
          - V(e-tree) is set when the service is created, and cannot change. AOS 8.11.69.R02 accepts
            it, AOS 8.11.162.R01 does not.
        type: str
        choices:
          - e-lan
          - e-line
          - e-tree
      description:
        description:
          - Description of the service.
        type: str
      multicast_mode:
        description:
          - How the service sends broadcast and multicast traffic. The default value is V(head-end).
          - AOS refuses this change while the service is enabled. The module disables the service, makes
            the change and enables it again.
        type: str
        choices:
          - head-end
          - tandem
      vlan_xlation:
        description:
          - VLAN translation. The default value is V(disable).
          - AOS also changes it on the access ports of the service.
          - With O(state=replaced) and O(state=overridden), it does not change when it is left out.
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
      - C(overridden) makes the whole resource match the task. SPB services found on the switch that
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
- name: Create SPB services
  ale.aos8.aos8_service_spb:
    config:
      - service_id: 1310
        isid: 11310
        bvlan: 4001
        description: cameras
      - service_id: 1311
        isid: 11311
        bvlan: 4002
        multicast_mode: tandem
        vlan_xlation: enable
        admin_state: disable
      - service_id: 1312
        isid: 11312
        bvlan: 4001
        service_type: e-line
    state: merged

# Commands sent to the switch
# ---------------------------
# service 1310 spb isid 11310 bvlan 4001 description "cameras"
# service 1311 spb isid 11311 bvlan 4002 multicast-mode tandem vlan-xlation enable admin-state disable
# service 1312 spb isid 11312 bvlan 4001 pseudo-wire enable

- name: Change the services
  ale.aos8.aos8_service_spb:
    config:
      - service_id: 1310
        multicast_mode: tandem
        description: cameras floor 1
      - service_id: 1311
        admin_state: enable
      - service_id: 1312
        service_type: e-lan
    state: merged

# Commands sent to the switch
# ---------------------------
# service 1310 admin-state disable
# service 1310 multicast-mode tandem
# service 1310 description "cameras floor 1"
# service 1310 admin-state enable
# service 1311 admin-state enable
# service 1312 pseudo-wire disable

- name: Read the services from the switch
  ale.aos8.aos8_service_spb:
    state: gathered

- name: Make a service match the task exactly (the options left out go back to their default value)
  ale.aos8.aos8_service_spb:
    config:
      - service_id: 1310
        isid: 11310
        bvlan: 4001
    state: replaced

# Commands sent to the switch
# ---------------------------
# service 1310 admin-state disable
# service 1310 multicast-mode head-end
# no service 1310 description
# service 1310 admin-state enable

- name: Keep only one service (every other SPB service is removed)
  ale.aos8.aos8_service_spb:
    config:
      - service_id: 1312
        isid: 11312
        bvlan: 4001
        service_type: e-line
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# service 1310 admin-state disable
# no service 1310
# service 1311 admin-state disable
# no service 1311
# service 1312 pseudo-wire enable

- name: Create an E-Tree
  ale.aos8.aos8_service_spb:
    config:
      - service_id: 1311
        isid: 11311
        bvlan: 4001
        service_type: e-tree
    state: merged

# Commands sent to the switch
# ---------------------------
# service 1311 spb isid 11311 bvlan 4001 e-tree enable

- name: Show the command without connecting to the switch
  ale.aos8.aos8_service_spb:
    config:
      - service_id: 20
        isid: 10020
        bvlan: 4001
        description: voice
    state: rendered

# Value returned as rendered
# --------------------------
# - service 20 spb isid 10020 bvlan 4001 description "voice"

- name: Convert configuration lines into structured data
  ale.aos8.aos8_service_spb:
    running_config: |
      service 100 spb isid 10100 bvlan 4001 multicast-mode tandem description "voice" vlan-xlation enable
    state: parsed

# Value returned as parsed
# ------------------------
# - service_id: 100
#   isid: 10100
#   bvlan: 4001
#   multicast_mode: tandem
#   description: voice
#   vlan_xlation: enable
#   admin_state: enable

- name: Remove a service
  ale.aos8.aos8_service_spb:
    config:
      - service_id: 1312
    state: deleted

# Commands sent to the switch
# ---------------------------
# service 1312 admin-state disable
# no service 1312

- name: Remove every SPB service
  ale.aos8.aos8_service_spb:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no service 1310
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
    - service 1310 spb isid 11310 bvlan 4001 description "cameras"
    - service 1311 spb isid 11311 bvlan 4002 multicast-mode tandem vlan-xlation enable admin-state disable
    - service 1312 spb isid 11312 bvlan 4001 pseudo-wire enable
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
      isid: 10100
      bvlan: 4001
      multicast_mode: tandem
      description: voice
      vlan_xlation: enable
      admin_state: enable
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - service 20 spb isid 10020 bvlan 4001 description "voice"
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_spb.service_spb import (
    ServiceSpbArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service_spb.service_spb import (
    ServiceSpb,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=ServiceSpbArgs.argument_spec,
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

    result = ServiceSpb(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
