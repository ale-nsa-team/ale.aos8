#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_ip_static_route
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_ip_static_route
short_description: Resource module to configure IPv4 static routes
description:
  - This module manages the IPv4 static routes of Alcatel-Lucent Enterprise OmniSwitch devices running
    AOS 8.
  - A route is identified by its VRF, its destination and its next hop. Several routes can have the
    same destination.
version_added: 1.2.0
author:
  - Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - Each route needs one next hop, given by O(config[].gateway), O(config[].null_route), O(config[].interface)
    or O(config[].follows). The C(deleted) state also accepts a destination alone.
  - M(ale.aos8.aos8_static_routes) manages the same routes. Use only one of the two modules for a given
    route.
options:
  config:
    description:
      - A list of static routes.
    type: list
    elements: dict
    suboptions:
      destination:
        description:
          - Destination of the route, as in C(10.0.0.0/24) or C(10.0.0.0 255.255.255.0). An address
            alone is a host route.
        type: str
        required: true
      gateway:
        description:
          - IPv4 address of the next hop.
        type: str
      null_route:
        description:
          - Drops the traffic to the destination.
        type: bool
        default: false
      interface:
        description:
          - Name of the IP interface used as next hop.
        type: str
      follows:
        description:
          - IPv4 address whose route is followed to reach the destination (recursive route).
        type: str
      tag:
        description:
          - Tag of the route.
        type: int
      name:
        description:
          - Name of the route.
        type: str
      metric:
        description:
          - Metric of the route. The switch uses 1 when it is left out.
        type: int
      vrf_name:
        description:
          - Name of the VRF. The default VRF is used when it is left out.
        type: str
      default:
        description:
          - Says that the entry is in the default VRF, which is the case when O(config[].vrf_name) is
            left out.
        type: bool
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
      - C(replaced) makes the routes to each given destination match the task exactly. Other routes
        to the same destination are removed.
      - C(overridden) makes the whole resource match the task. Static routes found on the switch that
        are not in the task are removed, in every VRF.
      - C(deleted) removes the given routes, or every route to a destination given alone. Without O(config),
        every IPv4 static route is removed, in every VRF.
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
- name: Create static routes with each type of next hop
  ale.aos8.aos8_ip_static_route:
    config:
      - destination: 10.80.1.0/24
        gateway: 10.10.10.254
      - destination: 10.80.2.0/24
        gateway: 10.10.10.254
        metric: 5
        tag: 10
        name: Site two
      - destination: 10.80.3.0/24
        null_route: true
      - destination: 10.80.4.0/24
        interface: int_10
      - destination: 10.80.5.0/24
        follows: 10.90.0.1
    state: merged

# Commands sent to the switch
# ---------------------------
# ip static-route 10.80.1.0/24 gateway 10.10.10.254 metric 1
# ip static-route 10.80.2.0/24 gateway 10.10.10.254 metric 5 tag 10 name "Site two"
# ip static-route 10.80.3.0/24 gateway null metric 1
# ip static-route 10.80.4.0/24 interface int_10 metric 1
# ip static-route 10.80.5.0/24 follows 10.90.0.1 metric 1

- name: Create a static route in a VRF
  ale.aos8.aos8_ip_static_route:
    config:
      - destination: 10.81.0.0/24
        vrf_name: RED
        gateway: 10.10.31.254
    state: merged

# Commands sent to the switch
# ---------------------------
# vrf RED ip static-route 10.81.0.0/24 gateway 10.10.31.254 metric 1

- name: Change the metric and the name of a route
  ale.aos8.aos8_ip_static_route:
    config:
      - destination: 10.80.2.0/24
        gateway: 10.10.10.254
        metric: 7
        name: Site 2
    state: merged

# Commands sent to the switch
# ---------------------------
# ip static-route 10.80.2.0/24 gateway 10.10.10.254 metric 7 tag 10 name "Site 2"

- name: Replace the routes to a destination (the other next hop, the tag and the name are removed)
  ale.aos8.aos8_ip_static_route:
    config:
      - destination: 10.80.1.0/24
        gateway: 10.10.10.254
      - destination: 10.80.2.0/24
        gateway: 10.10.10.254
    state: replaced

# Commands sent to the switch
# ---------------------------
# no ip static-route 10.80.1.0/24 gateway 10.10.10.253
# no ip static-route 10.80.2.0/24 gateway 10.10.10.254
# ip static-route 10.80.2.0/24 gateway 10.10.10.254 metric 1

- name: Read the static routes from the switch
  ale.aos8.aos8_ip_static_route:
    state: gathered

- name: Keep only two routes (every other IPv4 static route is removed)
  ale.aos8.aos8_ip_static_route:
    config:
      - destination: 10.80.1.0/24
        gateway: 10.10.10.254
      - destination: 10.80.3.0/24
        null_route: true
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no ip static-route 10.80.4.0/24 interface int_10
# vrf RED no ip static-route 10.81.0.0/24 gateway 10.10.31.254

- name: Show the command for a route without connecting to the switch
  ale.aos8.aos8_ip_static_route:
    config:
      - destination: 0.0.0.0/0
        gateway: 192.168.1.1
        name: Default
    state: rendered

# Value returned as rendered
# --------------------------
# - ip static-route 0.0.0.0/0 gateway 192.168.1.1 metric 1 name "Default"

- name: Convert configuration lines into structured data
  ale.aos8.aos8_ip_static_route:
    running_config: |
      ip static-route 10.51.0.0/24 gateway 10.20.0.9 metric 1 tag 10 name "R One"
      ip static-route 10.52.0.0/24 gateway 0.0.0.0 metric 1
    state: parsed

# Value returned as parsed
# ------------------------
# - destination: 10.51.0.0/24
#   null_route: false
#   gateway: 10.20.0.9
#   name: R One
#   metric: 1
#   tag: 10
# - destination: 10.52.0.0/24
#   null_route: true
#   metric: 1

- name: Remove every route to a destination
  ale.aos8.aos8_ip_static_route:
    config:
      - destination: 10.80.3.0/24
    state: deleted

# Commands sent to the switch
# ---------------------------
# no ip static-route 10.80.3.0/24 gateway null

- name: Remove every IPv4 static route
  ale.aos8.aos8_ip_static_route:
    state: deleted

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# no ip static-route 10.80.1.0/24 gateway 10.10.10.254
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
    - ip static-route 10.80.1.0/24 gateway 10.10.10.254 metric 1
    - ip static-route 10.80.2.0/24 gateway 10.10.10.254 metric 5 tag 10 name "Site two"
    - ip static-route 10.80.3.0/24 gateway null metric 1
    - ip static-route 10.80.4.0/24 interface int_10 metric 1
    - ip static-route 10.80.5.0/24 follows 10.90.0.1 metric 1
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
    - destination: 10.51.0.0/24
      null_route: false
      gateway: 10.20.0.9
      name: R One
      metric: 1
      tag: 10
    - destination: 10.52.0.0/24
      null_route: true
      metric: 1
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - ip static-route 0.0.0.0/0 gateway 192.168.1.1 metric 1 name "Default"
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ip_static_route.ip_static_route import (
    IpStaticRouteArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.ip_static_route.ip_static_route import (
    IpStaticRoute,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=IpStaticRouteArgs.argument_spec,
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

    result = IpStaticRoute(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
