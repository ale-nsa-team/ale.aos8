#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_service_igmp_mld_proxy
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_service_igmp_mld_proxy
short_description: Resource module to configure the IGMP and MLD proxy of an EVPN service
description:
  - This module manages the IGMP and MLD proxy of EVPN services on Alcatel-Lucent Enterprise OmniSwitch
    devices running AOS 8.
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
  - The service must exist, with BGP EVPN. M(ale.aos8.aos8_service_vxlan) creates it.
  - AOS keeps O(config[].smet_on_multihome) when the proxy is disabled, but does not show it. The module
    sets it each time it enables the proxy.
options:
  config:
    description:
      - A list of EVPN services.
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
      igmp_mld_proxy:
        description:
          - Enables the proxy. It is needed, except with O(state=deleted), or when the proxy is already
            enabled and O(state=merged).
        type: str
        choices:
          - enable
          - disable
      igmp_proxy:
        description:
          - Proxy for IGMP. The default value is V(enable) once the proxy is enabled.
        type: str
        choices:
          - enable
          - disable
      mld_proxy:
        description:
          - Proxy for MLD. The default value is V(enable) once the proxy is enabled.
        type: str
        choices:
          - enable
          - disable
      smet_capability:
        description:
          - Selective multicast routes. The default value is V(enable) once the proxy is enabled.
        type: str
        choices:
          - enable
          - disable
      smet_on_multihome:
        description:
          - 'Which switches of an Ethernet segment announce the selective multicast routes: the designated
            forwarder, V(df), or V(all). The default value is V(df).'
          - AOS refuses to change it while the proxy is enabled. The module disables the proxy and enables
            it again.
        type: str
        choices:
          - df
          - all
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
      - C(overridden) makes the whole resource match the task. The proxy of the services that are not
        in the task is disabled, in every VRF.
      - C(deleted) disables the proxy of the given services. Without O(config), this is done for every
        service.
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
- name: Enable the proxy on two services, with options on the second one
  ale.aos8.aos8_service_igmp_mld_proxy:
    config:
      - service_id: 1300
        igmp_mld_proxy: enable
        vrf_name: RED
        igmp_proxy: enable
      - service_id: 1301
        igmp_mld_proxy: enable
        vrf_name: RED
        mld_proxy: disable
        smet_on_multihome: all
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 igmp-mld-proxy enable smet-on-multihome df
# vrf RED service 1301 igmp-mld-proxy enable smet-on-multihome all
# vrf RED service 1301 igmp-mld-proxy enable igmp-proxy enable mld-proxy disable smet-capability enable

- name: Give a service that has the proxy and a new one in the same list
  ale.aos8.aos8_service_igmp_mld_proxy:
    config:
      - service_id: 1300
        igmp_mld_proxy: enable
        mld_proxy: enable
        smet_capability: enable
        smet_on_multihome: df
      - service_id: 1302
        igmp_mld_proxy: enable
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1302 igmp-mld-proxy enable smet-on-multihome df

- name: Change the options of a service
  ale.aos8.aos8_service_igmp_mld_proxy:
    config:
      - service_id: 1300
        igmp_proxy: disable
        smet_capability: disable
      - service_id: 1301
        smet_on_multihome: df
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 igmp-mld-proxy enable igmp-proxy disable mld-proxy enable smet-capability disable
# vrf RED service 1301 igmp-mld-proxy disable
# vrf RED service 1301 igmp-mld-proxy enable smet-on-multihome df
# vrf RED service 1301 igmp-mld-proxy enable igmp-proxy enable mld-proxy disable smet-capability enable

- name: Read the proxy of the services from the switch
  ale.aos8.aos8_service_igmp_mld_proxy:
    state: gathered

- name: Make a service match the task exactly (the options left out go back to their default value)
  ale.aos8.aos8_service_igmp_mld_proxy:
    config:
      - service_id: 1300
        igmp_mld_proxy: enable
    state: replaced

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 igmp-mld-proxy enable igmp-proxy enable mld-proxy enable smet-capability enable

- name: Keep the proxy of one service (it is disabled on the others)
  ale.aos8.aos8_service_igmp_mld_proxy:
    config:
      - service_id: 1300
        igmp_mld_proxy: enable
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# vrf RED service 1301 igmp-mld-proxy disable
# vrf RED service 1302 igmp-mld-proxy disable

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_service_igmp_mld_proxy:
    config:
      - service_id: 100
        igmp_mld_proxy: enable
        vrf_name: BLUE
      - service_id: 130
        igmp_mld_proxy: enable
        default: true
    state: rendered

# Value returned as rendered
# --------------------------
# - vrf BLUE service 100 igmp-mld-proxy enable smet-on-multihome df
# - service 130 igmp-mld-proxy enable smet-on-multihome df

- name: Convert configuration lines into structured data
  ale.aos8.aos8_service_igmp_mld_proxy:
    running_config: |
      vrf RED service 100 igmp-mld-proxy enable mld-proxy disable  smet-on-multihome all
    state: parsed

# Value returned as parsed
# ------------------------
# - service_id: 100
#   igmp_mld_proxy: enable
#   vrf_name: RED
#   mld_proxy: disable
#   smet_on_multihome: all

- name: Disable the proxy of a service
  ale.aos8.aos8_service_igmp_mld_proxy:
    config:
      - service_id: 1300
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 igmp-mld-proxy disable

- name: Disable the proxy of every service
  ale.aos8.aos8_service_igmp_mld_proxy:
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf RED service 1301 igmp-mld-proxy disable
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
    - vrf RED service 1300 igmp-mld-proxy enable smet-on-multihome df
    - vrf RED service 1301 igmp-mld-proxy enable smet-on-multihome all
    - vrf RED service 1301 igmp-mld-proxy enable igmp-proxy enable mld-proxy disable smet-capability
      enable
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
      igmp_mld_proxy: enable
      vrf_name: RED
      mld_proxy: disable
      smet_on_multihome: all
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vrf BLUE service 100 igmp-mld-proxy enable smet-on-multihome df
    - service 130 igmp-mld-proxy enable smet-on-multihome df
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_igmp_mld_proxy.service_igmp_mld_proxy import (
    ServiceIgmpMldProxyArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service_igmp_mld_proxy.service_igmp_mld_proxy import (
    ServiceIgmpMldProxy,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=ServiceIgmpMldProxyArgs.argument_spec,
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

    result = ServiceIgmpMldProxy(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
