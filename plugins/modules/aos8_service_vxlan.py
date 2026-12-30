#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_service_vxlan
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_service_vxlan
short_description: Resource module to configure VXLAN services
description:
  - This module creates, changes and removes VXLAN services on Alcatel-Lucent Enterprise OmniSwitch
    devices running AOS 8, with or without BGP EVPN.
version_added: 1.2.0
author:
  - Samuel Yip Kah Yean (@samuelyip74)
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - In a VRF other than the default one, a service needs O(config[].bgp_evpn=enable). In the default
    VRF, BGP EVPN is not possible.
  - The number and the network identifier of a service cannot change. Remove the service first.
  - AOS refuses to remove a service that has access points or IP interfaces.
  - The options from O(config[].bridge_type) to O(config[].redist_source_vrf) are for a service with
    BGP EVPN.
  - The route map of a source VRF must exist. M(ale.aos8.aos8_route_maps) creates it.
  - The service needs an IP interface before a source VRF is removed or gets another route map. The
    module gives a warning when the switch keeps an entry.
options:
  config:
    description:
      - A list of services.
    type: list
    elements: dict
    suboptions:
      vrf_name:
        description:
          - Name of the VRF. The default VRF is used when it is left out. For an existing service, the
            module reads it from the switch.
        type: str
      vrf_default:
        description:
          - Says that the service is in the default VRF, which is the case when O(config[].vrf_name)
            is left out.
        type: bool
      service_id:
        description:
          - Number of the service, from 1 to 32767.
        type: int
        required: true
      service_id_range_end:
        description:
          - Last service number, to configure a range of services.
        type: int
      vxlan_id:
        description:
          - VXLAN network identifier, from 1 to 16777215. It is needed, except with O(state=deleted).
        type: int
      vxlan_id_range_end:
        description:
          - Last network identifier. The range must have as many numbers as the range of services.
        type: int
      vxlan_id_dotted:
        description:
          - VXLAN network identifier in dotted format, for example V(0.4.176) for 1200.
        type: str
      vxlan_id_dotted_range_end:
        description:
          - Last network identifier in dotted format.
        type: str
      description:
        description:
          - Description of the service.
        type: str
      multicast_mode:
        description:
          - How the service sends broadcast and multicast traffic. The default value is V(hybrid).
          - AOS refuses this change while the service is enabled. The module disables the service, makes
            the change and enables it again.
        type: str
        choices:
          - tandem
          - head-end
          - hybrid
      vlan_xlation:
        description:
          - VLAN translation. AOS always enables it on a service with BGP EVPN.
          - With O(state=replaced) and O(state=overridden), it does not change when it is left out.
        type: str
        choices:
          - enable
          - disable
      remove_ingress_tag:
        description:
          - Removes the VLAN tag of the frames that enter the service.
          - With O(state=replaced) and O(state=overridden), it does not change when it is left out,
            because its default value depends on the bridge type.
        type: str
        choices:
          - enable
          - disable
      bgp_evpn:
        description:
          - Enables BGP EVPN. It cannot be disabled afterwards.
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
      vpn_type:
        description:
          - V(fabric-vpn) is a service for symmetric routing, and V(site-meta-vpn) one that connects
            sites. The default value is V(default).
        type: str
        choices:
          - site-meta-vpn
          - fabric-vpn
          - default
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
      oism:
        description:
          - Optimized inter-subnet multicast. It needs O(config[].vpn_type=fabric-vpn). The default
            value is V(disable).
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
      igmp_mld_proxy:
        description:
          - Proxy for IGMP and MLD. The proxy is enabled when this option is given, unless O(config[].igmp_mld_proxy.enabled)
            is V(false).
        type: dict
        suboptions:
          enabled:
            description:
              - Enables the proxy.
            type: bool
            default: true
          igmp_proxy:
            description:
              - Proxy for IGMP. The default value is V(enable).
            type: str
            choices:
              - enable
              - disable
          mld_proxy:
            description:
              - Proxy for MLD. The default value is V(enable).
            type: str
            choices:
              - enable
              - disable
          smet_capability:
            description:
              - Selective multicast routes. The default value is V(enable).
            type: str
            choices:
              - enable
              - disable
          smet_on_multihome:
            description:
              - 'Which switches of an Ethernet segment announce the selective multicast routes: the
                designated forwarder, V(df), or V(all). The default value is V(df).'
            type: str
            choices:
              - df
              - all
      route_targets:
        description:
          - The route targets. AOS makes one from the service when there is none. With O(state=merged),
            the ones already on the switch stay.
          - AOS refuses this change while the service is enabled. The module disables the service, makes
            the change and enables it again.
        type: list
        elements: dict
        suboptions:
          direction:
            description:
              - Use of the route target.
            type: str
            required: true
            choices:
              - both
              - import
              - export
          value:
            description:
              - The route target, for example V(65001:100) or V(1.1.1.2:100).
            type: str
            required: true
      redist_source_vrf:
        description:
          - The VRFs whose routes the service announces. It needs O(config[].vpn_type=fabric-vpn). With
            O(state=merged), the ones already on the switch stay.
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
      - C(overridden) makes the whole resource match the task. VXLAN services found on the switch that
        are not in the task are removed, in every VRF. Services of another type stay.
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
- name: Create EVPN services in a VRF
  ale.aos8.aos8_service_vxlan:
    config:
      - service_id: 1300
        vxlan_id: 1300
        description: users floor 1
        vrf_name: RED
        bgp_evpn: enable
      - service_id: 1301
        vxlan_id: 1301
        vpn_type: fabric-vpn
        vrf_name: RED
        bgp_evpn: enable
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 vxlan vnid 1300 bgp-evpn enable description "users floor 1" vlan-xlation enable
# vrf RED service 1301 vxlan vnid 1301 bgp-evpn enable vlan-xlation enable vpn-type fabric-vpn

- name: Create a range of services in the default VRF
  ale.aos8.aos8_service_vxlan:
    config:
      - service_id: 1310
        service_id_range_end: 1311
        vxlan_id: 1310
        vxlan_id_range_end: 1311
        vrf_default: true
        multicast_mode: head-end
        admin_state: disable
    state: merged

# Commands sent to the switch
# ---------------------------
# service 1310 vxlan vnid 1310 multicast-mode head-end admin-state disable
# service 1311 vxlan vnid 1311 multicast-mode head-end admin-state disable

- name: Give existing services and a new one in the same list, with a dotted network identifier
  ale.aos8.aos8_service_vxlan:
    config:
      - service_id: 1300
        vxlan_id: 1300
        vrf_name: RED
        bgp_evpn: enable
      - service_id: 1312
        vxlan_id_dotted: 0.5.32
        vlan_xlation: enable
    state: merged

# Commands sent to the switch
# ---------------------------
# service 1312 vxlan vnid 1312 vlan-xlation enable

- name: Change several options of services
  ale.aos8.aos8_service_vxlan:
    config:
      - service_id: 1300
        vxlan_id: 1300
        description: users
        remove_ingress_tag: enable
      - service_id: 1310
        vxlan_id: 1310
        admin_state: enable
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 description "users"
# vrf RED service 1300 remove-ingress-tag enable
# service 1310 admin-state enable

- name: Change the multicast mode of an enabled service
  ale.aos8.aos8_service_vxlan:
    config:
      - service_id: 1300
        vxlan_id: 1300
        multicast_mode: tandem
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 admin-state disable
# vrf RED service 1300 multicast-mode tandem
# vrf RED service 1300 admin-state enable

- name: Put options back to their default value
  ale.aos8.aos8_service_vxlan:
    config:
      - service_id: 1311
        vxlan_id: 1311
        bgp_evpn: disable
        multicast_mode: hybrid
        remove_ingress_tag: disable
        vlan_xlation: disable
        vpn_type: default
    state: merged

# Commands sent to the switch
# ---------------------------
# service 1311 multicast-mode hybrid

- name: Create an EVPN service with its route targets and its flooding options
  ale.aos8.aos8_service_vxlan:
    config:
      - service_id: 1303
        vxlan_id: 1303
        bridge_type: vlan-based
        broadcast: disable
        unknown_multicast: enable
        route_targets:
          - direction: both
            value: 65001:1303
          - direction: import
            value: '65001:9'
          - direction: export
            value: '65001:8'
        igmp_mld_proxy:
          enabled: true
          igmp_proxy: enable
          mld_proxy: disable
          smet_capability: enable
          smet_on_multihome: all
        proxy_arp:
          arp_suppression: disable
          arp_unknown_options: discard
        vrf_name: RED
        bgp_evpn: enable
    state: merged

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# vrf RED service 1303 proxy-arp arp-suppression disable
# vrf RED service 1303 vxlan vnid 1303 bgp-evpn enable vlan-xlation enable
# vrf RED service 1303 bridge-type vlan-based
# vrf RED service 1303 bgp-evpn broadcast disable
# vrf RED service 1303 bgp-evpn route-target both 65001:1303

- name: Announce the routes of a VRF from a fabric service, with multicast routing
  ale.aos8.aos8_service_vxlan:
    config:
      - service_id: 1301
        oism: enable
        redist_source_vrf:
          - vrf_name: BLUE
          - vrf_name: RED
            route_map: R1
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED service 1301 oism enable
# vrf RED service 1301 redist source-vrf BLUE all-routes
# vrf RED service 1301 redist source-vrf RED route-map R1

- name: Make an EVPN service match the task exactly
  ale.aos8.aos8_service_vxlan:
    config:
      - service_id: 1303
        vxlan_id: 1303
        bridge_type: enhanced-vlan-bundle
        broadcast: enable
        unknown_unicast: disable
        oism: disable
        route_targets:
          - direction: import
            value: '65001:9'
        vrf_name: RED
        bgp_evpn: enable
    state: replaced

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# vrf RED no service 1303 bgp-evpn route-target both 65001:1303
# vrf RED service 1303 bridge-type enhanced-vlan-bundle
# vrf RED service 1303 igmp-mld-proxy disable

- name: Read the services from the switch
  ale.aos8.aos8_service_vxlan:
    state: gathered

- name: Make a service match the task exactly (the options left out go back to their default value)
  ale.aos8.aos8_service_vxlan:
    config:
      - service_id: 1300
        vxlan_id: 1300
        vrf_name: RED
    state: replaced

# Commands sent to the switch
# ---------------------------
# vrf RED service 1300 admin-state disable
# vrf RED service 1300 multicast-mode hybrid
# vrf RED no service 1300 description
# vrf RED service 1300 admin-state enable

- name: Keep only one service (every other VXLAN service is removed)
  ale.aos8.aos8_service_vxlan:
    config:
      - service_id: 1300
        vxlan_id: 1300
        vrf_name: RED
        bgp_evpn: enable
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# vrf RED no service 1301 redist source-vrf BLUE
# vrf RED no service 1301
# vrf RED no service 1303
# no service 1310
# no service 1311
# no service 1312

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_service_vxlan:
    config:
      - service_id: 200
        vxlan_id_dotted: 0.7.208
        vxlan_id_dotted_range_end: 0.7.209
        service_id_range_end: 201
        vpn_type: site-meta-vpn
        unknown_unicast: enable
        igmp_mld_proxy:
          enabled: false
          igmp_proxy: disable
          mld_proxy: enable
          smet_capability: disable
          smet_on_multihome: df
        unknown_multicast: disable
        vrf_name: RED
        bgp_evpn: enable
    state: rendered

# Value returned as rendered
# --------------------------
# - vrf RED service 200 vxlan vnid 2000 bgp-evpn enable vlan-xlation enable vpn-type site-meta-vpn
# - vrf RED service 200 bgp-evpn unknown-unicast enable
# - vrf RED service 200 bgp-evpn unknown-multicast disable
# - vrf RED service 201 vxlan vnid 2001 bgp-evpn enable vlan-xlation enable vpn-type site-meta-vpn
# - vrf RED service 201 bgp-evpn unknown-unicast enable
# - vrf RED service 201 bgp-evpn unknown-multicast disable

- name: Convert configuration lines into structured data
  ale.aos8.aos8_service_vxlan:
    running_config: |
      vrf RED service 100 vxlan vnid 1000 bgp-evpn enable description "users" vlan-xlation enable
      service 130 vxlan vnid 1300 multicast-mode head-end admin-state disable
    state: parsed

# Value returned as parsed
# ------------------------
# - service_id: 100
#   vxlan_id: 1000
#   vrf_name: RED
#   bgp_evpn: enable
#   description: users
#   vlan_xlation: enable
#   admin_state: enable
# - service_id: 130
#   vxlan_id: 1300
#   multicast_mode: head-end
#   admin_state: disable

- name: Remove a service
  ale.aos8.aos8_service_vxlan:
    config:
      - service_id: 1300
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf RED no service 1300

- name: Remove every VXLAN service
  ale.aos8.aos8_service_vxlan:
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
    - vrf RED service 1300 vxlan vnid 1300 bgp-evpn enable description "users floor 1" vlan-xlation
      enable
    - vrf RED service 1301 vxlan vnid 1301 bgp-evpn enable vlan-xlation enable vpn-type fabric-vpn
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
      vxlan_id: 1000
      vrf_name: RED
      bgp_evpn: enable
      description: users
      vlan_xlation: enable
      admin_state: enable
    - service_id: 130
      vxlan_id: 1300
      multicast_mode: head-end
      admin_state: disable
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - vrf RED service 200 vxlan vnid 2000 bgp-evpn enable vlan-xlation enable vpn-type site-meta-vpn
    - vrf RED service 200 bgp-evpn unknown-unicast enable
    - vrf RED service 200 bgp-evpn unknown-multicast disable
    - vrf RED service 201 vxlan vnid 2001 bgp-evpn enable vlan-xlation enable vpn-type site-meta-vpn
    - vrf RED service 201 bgp-evpn unknown-unicast enable
    - vrf RED service 201 bgp-evpn unknown-multicast disable
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.service_vxlan.service_vxlan import (
    ServiceVxlanArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service_vxlan.service_vxlan import (
    ServiceVxlan,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=ServiceVxlanArgs.argument_spec,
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

    result = ServiceVxlan(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
