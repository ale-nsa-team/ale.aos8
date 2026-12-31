#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_service_bgp_evpn
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_service_bgp_evpn
short_description: Resource module to configure the EVPN settings of a service
description:
  - This module manages the settings that belong to BGP EVPN of VXLAN services on Alcatel-Lucent Enterprise
    OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - Samuel Yip Kah Yean (@samuelyip74)
  - Mathias Guillemot (@mathias-gt)
notes:
  - In new playbooks, prefer M(ale.aos8.aos8_service_vxlan), which has the options of several modules
    in one.
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The service must exist. M(ale.aos8.aos8_service_vxlan) creates it.
  - M(ale.aos8.aos8_service_redist_source_vrf) manages the same entries as O(config[].redist_source_vrf).
    Use one or the other for a service.
  - The service needs an IP interface before a source VRF is removed or gets another route map. The
    module gives a warning when the switch keeps an entry.
  - M(ale.aos8.aos8_service_igmp_mld_proxy) and M(ale.aos8.aos8_service_bgp_evpn_route_target) manage
    the other EVPN settings of a service.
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
      bgp_evpn:
        description:
          - BGP EVPN. It cannot be disabled once it is enabled.
        type: str
        choices:
          - enable
          - disable
      igmp_mld_proxy:
        description:
          - Proxy for IGMP and MLD. The default value is V(disable). Its options are in M(ale.aos8.aos8_service_igmp_mld_proxy).
        type: str
        choices:
          - enable
          - disable
      proxy_arp:
        description:
          - Proxy ARP of an EVPN service. AOS always enables it, and each option changes one part of
            it.
          - It is supported on the OmniSwitch 6860N-U28 with AOS 8.11.162.R01, and on every OmniSwitch
            that supports EVPN with AOS 8.11.69.R02.
        type: dict
        suboptions:
          arp_suppression:
            description:
              - What the switch does with the ARP requests. V(complete) answers them and floods nothing,
                and V(disable) floods them in the service. The default value is V(complete).
            type: str
            choices:
              - complete
              - disable
          arp_probe:
            description:
              - Sends a request to a host before its old ARP entry is removed. The default value is
                V(enable).
            type: str
            choices:
              - enable
              - disable
          arp_unknown_options:
            description:
              - What the switch does with the ARP requests that have unknown options. The default value
                is V(discard).
            type: str
            choices:
              - reply
              - forward
              - discard
          unicast_forward:
            description:
              - Forwards the ARP requests for a known address to the network as unicast. The default
                value is V(disable).
            type: str
            choices:
              - enable
              - disable
      bridge_type:
        description:
          - How the VLANs map to the service. V(vlan-based) is one VLAN for one service. The default
            value is V(enhanced-vlan-bundle).
          - It is not possible for a service with O(config[].vpn_type=fabric-vpn).
          - AOS refuses this change while the service is enabled. The module disables the service, makes
            the change and enables it again.
        type: str
        choices:
          - vlan-based
          - enhanced-vlan-bundle
      vpn_type:
        description:
          - V(fabric-vpn) is a service for symmetric routing, and V(site-meta-vpn) one that connects
            sites. The default value is V(default).
        type: str
        choices:
          - site-meta-vpn
          - fabric-vpn
          - default
      broadcast:
        description:
          - Floods the broadcast traffic. The default value is V(enable).
        type: str
        choices:
          - enable
          - disable
      unknown_unicast:
        description:
          - Floods the unknown unicast traffic. The default value is V(disable).
        type: str
        choices:
          - enable
          - disable
      unknown_multicast:
        description:
          - Floods the unknown multicast traffic. The default value is V(enable), and AOS does not support
            V(disable).
        type: str
        choices:
          - enable
          - disable
      redist_source_vrf:
        description:
          - The VRFs whose routes the service announces. It needs O(config[].vpn_type=fabric-vpn).
          - With O(state=merged), the ones already on the switch stay.
        type: list
        elements: dict
        suboptions:
          vrf_name:
            description:
              - Name of the source VRF. V(default) is the default VRF.
            type: str
            required: true
          route_map:
            description:
              - Name of the route map that filters the routes. Every route is announced when it is left
                out. A service always announces the routes of its own VRF, so only an entry with a route
                map is shown for this VRF.
            type: str
      oism:
        description:
          - Optimized inter-subnet multicast. It needs O(config[].vpn_type=fabric-vpn). The default
            value is V(disable).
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
      - C(replaced) makes each given service match the task exactly. The options that are left out go
        back to their default value, except O(config[].bgp_evpn).
      - C(overridden) does the same, and puts the other EVPN services back to the default values, in
        every VRF.
      - C(deleted) puts the options of the given services back to their default value. Without O(config),
        this is done for every EVPN service. BGP EVPN stays enabled.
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
- name: Make a service VLAN based (the service is disabled during the change)
  ale.aos8.aos8_service_bgp_evpn:
    config:
      - service_id: 1300
        vrf: RED
        bridge_type: vlan-based
        broadcast: disable
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 admin-state disable
# vrf RED service 1300 bridge-type vlan-based
# vrf RED service 1300 bgp-evpn broadcast disable
# vrf RED service 1300 admin-state enable

- name: Make a service a fabric service with multicast routing
  ale.aos8.aos8_service_bgp_evpn:
    config:
      - service_id: 1301
        bgp_evpn: enable
        vpn_type: fabric-vpn
        oism: enable
        igmp_mld_proxy: enable
        unknown_multicast: enable
        redist_source_vrf:
          - vrf_name: BLUE
          - vrf_name: RED
            route_map: R1
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1301 vpn-type fabric-vpn
# vrf RED service 1301 oism enable
# vrf RED service 1301 igmp-mld-proxy enable
# vrf RED service 1301 redist source-vrf BLUE all-routes
# vrf RED service 1301 redist source-vrf RED route-map R1

- name: Give an existing service and a new setting in the same list
  ale.aos8.aos8_service_bgp_evpn:
    config:
      - service_id: 1300
        bridge_type: vlan-based
      - service_id: 1301
        unknown_unicast: enable
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1301 bgp-evpn unknown-unicast enable

- name: Filter the announced routes with a route map (the entry is created again)
  ale.aos8.aos8_service_bgp_evpn:
    config:
      - service_id: 1301
        redist_source_vrf:
          - vrf_name: BLUE
            route_map: R1
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED no service 1301 redist source-vrf BLUE
# vrf RED service 1301 redist source-vrf BLUE route-map R1

- name: Flood the ARP requests of a service
  ale.aos8.aos8_service_bgp_evpn:
    config:
      - service_id: 1300
        vrf: RED
        proxy_arp:
          arp_suppression: disable
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 proxy-arp arp-suppression disable

- name: Change the other options of proxy ARP
  ale.aos8.aos8_service_bgp_evpn:
    config:
      - service_id: 1300
        proxy_arp:
          arp_suppression: disable
          arp_probe: disable
          arp_unknown_options: reply
          unicast_forward: enable
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 proxy-arp arp-probe disable
# vrf RED service 1300 proxy-arp arp-unknown-options reply
# vrf RED service 1300 proxy-arp arp-unknown-options unicast-forward enable

- name: Put options of proxy ARP back to their default value
  ale.aos8.aos8_service_bgp_evpn:
    config:
      - service_id: 1300
        proxy_arp:
          arp_suppression: complete
          arp_probe: enable
          arp_unknown_options: forward
          unicast_forward: disable
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 proxy-arp arp-suppression complete
# vrf RED service 1300 proxy-arp arp-probe enable
# vrf RED service 1300 proxy-arp arp-unknown-options forward
# vrf RED service 1300 proxy-arp arp-unknown-options unicast-forward disable

- name: Read the EVPN services from the switch
  ale.aos8.aos8_service_bgp_evpn:
    state: gathered

- name: Make a service match the task exactly (the options left out go back to their default value)
  ale.aos8.aos8_service_bgp_evpn:
    config:
      - service_id: 1300
        broadcast: disable
      - service_id: 1301
        vpn_type: default
        oism: disable
        igmp_mld_proxy: disable
        unknown_unicast: disable
        broadcast: enable
    state: replaced

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 admin-state disable
# vrf RED service 1300 bridge-type enhanced-vlan-bundle
# vrf RED service 1300 admin-state enable
# vrf RED no service 1301 redist source-vrf RED
# vrf RED no service 1301 redist source-vrf BLUE
# vrf RED service 1301 oism disable
# vrf RED service 1301 vpn-type default
# vrf RED service 1301 bgp-evpn unknown-unicast disable
# vrf RED service 1301 igmp-mld-proxy disable

- name: Keep the settings of one service (the others go back to their default value)
  ale.aos8.aos8_service_bgp_evpn:
    config:
      - service_id: 1301
        broadcast: disable
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# vrf RED service 1300 bgp-evpn broadcast enable
# vrf RED service 1301 bgp-evpn broadcast disable

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_service_bgp_evpn:
    config:
      - service_id: 100
        vrf: BLUE
        bridge_type: vlan-based
      - service_id: 101
        vrf: BLUE
        vpn_type: site-meta-vpn
        unknown_multicast: disable
    state: rendered

# Value returned as rendered
# --------------------------
# - vrf BLUE service 100 bridge-type vlan-based
# - vrf BLUE service 101 vpn-type site-meta-vpn
# - vrf BLUE service 101 bgp-evpn unknown-multicast disable

- name: Convert configuration lines into structured data
  ale.aos8.aos8_service_bgp_evpn:
    running_config: "vrf RED service 110 vxlan vnid 1100 bgp-evpn enable bridge-type vlan-based vlan-xlation\
      \ enable\nvrf RED service 110 igmp-mld-proxy enable \n"
    state: parsed

# Value returned as parsed
# ------------------------
# - service_id: 110
#   vrf: RED
#   bgp_evpn: enable
#   bridge_type: vlan-based
#   igmp_mld_proxy: enable

- name: Put the settings of a service back to their default value
  ale.aos8.aos8_service_bgp_evpn:
    config:
      - service_id: 1301
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf RED service 1301 bgp-evpn broadcast enable

- name: Put the settings of every service back to their default value
  ale.aos8.aos8_service_bgp_evpn:
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 bgp-evpn unknown-unicast disable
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
    - vrf RED service 1300 bridge-type vlan-based
    - vrf RED service 1300 bgp-evpn broadcast disable
    - vrf RED service 1300 admin-state enable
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
      bgp_evpn: enable
      bridge_type: vlan-based
      igmp_mld_proxy: enable
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vrf BLUE service 100 bridge-type vlan-based
    - vrf BLUE service 101 vpn-type site-meta-vpn
    - vrf BLUE service 101 bgp-evpn unknown-multicast disable
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_bgp_evpn.service_bgp_evpn import (
    ServiceBgpEvpnArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service_bgp_evpn.service_bgp_evpn import (
    ServiceBgpEvpn,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=ServiceBgpEvpnArgs.argument_spec,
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

    result = ServiceBgpEvpn(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
