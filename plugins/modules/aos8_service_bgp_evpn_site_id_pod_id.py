#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_service_bgp_evpn_site_id_pod_id
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_service_bgp_evpn_site_id_pod_id
short_description: Resource module to configure the site and the pod of a switch in an EVPN fabric
description:
  - This module manages the site and pod identifiers of the border leaves and border spines of an EVPN
    fabric, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - In new playbooks, prefer M(ale.aos8.aos8_evpn_global), which has the options of several modules
    in one.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - AOS cannot change the identifiers. The module removes them and sets the new ones.
options:
  config:
    description:
      - The identifiers. They are both needed, except with O(state=deleted).
    type: dict
    suboptions:
      site_id:
        description:
          - Site identifier, two bytes separated by a dot, for example V(1.1).
        type: str
      pod_id:
        description:
          - Pod identifier, from 1 to 255.
        type: int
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
      - C(overridden) does the same as C(merged).
      - C(deleted) removes the identifiers. O(config) is not needed.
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
- name: Set the site and pod identifiers
  ale.aos8.aos8_service_bgp_evpn_site_id_pod_id:
    config:
      site_id: '1.1'
      pod_id: 1
    state: merged

# Commands sent to the switch
# ---------------------------
# service bgp-evpn site-id 1.1 pod-id 1

- name: Change the pod only
  ale.aos8.aos8_service_bgp_evpn_site_id_pod_id:
    config:
      pod_id: 2
    state: merged

# Commands sent to the switch
# ---------------------------
# no service bgp-evpn site-id
# service bgp-evpn site-id 1.1 pod-id 2

- name: Read the identifiers from the switch
  ale.aos8.aos8_service_bgp_evpn_site_id_pod_id:
    state: gathered

- name: Change both identifiers, replaced state
  ale.aos8.aos8_service_bgp_evpn_site_id_pod_id:
    config:
      site_id: '2.2'
      pod_id: 1
    state: replaced

# Commands sent to the switch
# ---------------------------
# no service bgp-evpn site-id
# service bgp-evpn site-id 2.2 pod-id 1

- name: Change both identifiers, overridden state
  ale.aos8.aos8_service_bgp_evpn_site_id_pod_id:
    config:
      site_id: '2.3'
      pod_id: 4
    state: overridden

# Commands sent to the switch
# ---------------------------
# no service bgp-evpn site-id
# service bgp-evpn site-id 2.3 pod-id 4

- name: Show the command without connecting to the switch
  ale.aos8.aos8_service_bgp_evpn_site_id_pod_id:
    config:
      site_id: '1.2'
      pod_id: 3
    state: rendered

# Value returned as rendered
# --------------------------
# - service bgp-evpn site-id 1.2 pod-id 3

- name: Convert a configuration line into structured data
  ale.aos8.aos8_service_bgp_evpn_site_id_pod_id:
    running_config: |
      service bgp-evpn site-id 1.2 pod-id 3
    state: parsed

# Value returned as parsed
# ------------------------
# site_id: '1.2'
# pod_id: 3

- name: Remove the identifiers
  ale.aos8.aos8_service_bgp_evpn_site_id_pod_id:
    state: deleted

# Commands sent to the switch
# ---------------------------
# no service bgp-evpn site-id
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
    - service bgp-evpn site-id 1.1 pod-id 1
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
    site_id: '1.2'
    pod_id: 3
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - service bgp-evpn site-id 1.2 pod-id 3
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_bgp_evpn_site_id_pod_id.service_bgp_evpn_site_id_pod_id import (
    ServiceBgpEvpnSiteIdPodIdArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service_bgp_evpn_site_id_pod_id.service_bgp_evpn_site_id_pod_id import (
    ServiceBgpEvpnSiteIdPodId,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=ServiceBgpEvpnSiteIdPodIdArgs.argument_spec,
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

    result = ServiceBgpEvpnSiteIdPodId(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
