#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_prefix_lists
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_prefix_lists
short_description: Resource module to configure the prefix lists used to select routes
description:
  - This module manages the lists of prefixes that select routes, C(ip access-list) and C(ipv6 access-list)
    in AOS, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8. They are not lists that filter
    traffic.
  - A route map uses a prefix list to select the routes to redistribute, to import or to export.
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - An IPv4 and an IPv6 prefix list of the same VRF cannot have the same name.
  - Create the VRF first, then the prefix lists, the route maps, and what uses the route maps. Remove
    them in the opposite order.
  - AOS uses the longest prefix that matches a route. The entries of a prefix list have no order, so
    they have no sequence number.
  - 'Without a keyword, AOS takes all the subnets of a prefix. This module always gives the keyword:
    a prefix alone is this exact route, as for the other vendors.'
  - New entries are added before the other ones are removed.
  - AOS refuses to remove a prefix list that a route map uses.
options:
  config:
    description:
      - A list of prefix lists, for each VRF and address family.
    type: list
    elements: dict
    suboptions:
      vrf:
        description:
          - Name of the VRF. The default VRF is used when it is left out.
        type: str
      afi:
        description:
          - Address family.
        type: str
        required: true
        choices:
          - ipv4
          - ipv6
      prefix_lists:
        description:
          - The prefix lists.
        type: list
        elements: dict
        suboptions:
          name:
            description:
              - Name of the prefix list, 20 characters at most.
            type: str
            required: true
          entries:
            description:
              - The prefixes of the list.
            type: list
            elements: dict
            suboptions:
              prefix:
                description:
                  - Address and prefix length, as in V(10.1.0.0/16).
                type: str
                required: true
              action:
                description:
                  - What a route that matches gets. A new entry has V(permit) when it is left out.
                type: str
                choices:
                  - permit
                  - deny
              le:
                description:
                  - Highest prefix length that matches. AOS knows only V(32) for IPv4 and V(128) for
                    IPv6, which select the prefix and all its subnets. When it is left out, a new entry
                    selects this exact route.
                type: int
              aggregate:
                description:
                  - Announces the prefix as one route when there is a route for it or for one of its
                    subnets. It needs O(config[].prefix_lists[].entries[].action=permit) and cannot
                    be used with O(config[].prefix_lists[].entries[].le).
                type: bool
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot ip-routing) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given prefix lists and prefixes. The other prefixes of a list stay.
      - C(replaced) makes each given prefix list match the task exactly. Its other prefixes are removed.
      - C(overridden) does the same, and removes the prefix lists that are not in the task, in every
        VRF.
      - C(deleted) removes the given prefix lists. Without O(config[].prefix_lists), every prefix list
        of this VRF and address family is removed. Without O(config), every prefix list is removed.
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
- name: Create prefix lists in two VRFs
  ale.aos8.aos8_prefix_lists:
    config:
      - afi: ipv4
        prefix_lists:
          - name: DC-SUBNETS
            entries:
              - prefix: 10.100.120.0/24
              - prefix: 10.100.130.0/24
                action: permit
          - name: CAMPUS
            entries:
              - prefix: 172.16.0.0/12
                action: permit
                le: 32
      - vrf: RED
        afi: ipv4
        prefix_lists:
          - name: DC-SUBNETS
            entries:
              - prefix: 10.0.0.0/8
                aggregate: true
              - prefix: 10.9.0.0/16
                action: deny
                le: 32
    state: merged

# Commands sent to the switch
# ---------------------------
# ip access-list "DC-SUBNETS"
# ip access-list "CAMPUS"
# vrf RED ip access-list "DC-SUBNETS"
# ip access-list "DC-SUBNETS" address 10.100.120.0/24 action permit redist-control no-subnets
# ip access-list "DC-SUBNETS" address 10.100.130.0/24 action permit redist-control no-subnets
# ip access-list "CAMPUS" address 172.16.0.0/12 action permit redist-control all-subnets
# vrf RED ip access-list "DC-SUBNETS" address 10.0.0.0/8 action permit redist-control aggregate
# vrf RED ip access-list "DC-SUBNETS" address 10.9.0.0/16 action deny redist-control all-subnets

- name: Add an IPv6 prefix list
  ale.aos8.aos8_prefix_lists:
    config:
      - afi: ipv6
        prefix_lists:
          - name: DC-V6
            entries:
              - prefix: 2001:db8:120::/48
              - prefix: 2001:DB8:9::/48
                le: 128
                action: deny
    state: merged

# Commands sent to the switch
# ---------------------------
# ipv6 access-list "DC-V6"
# ipv6 access-list "DC-V6" address 2001:db8:120::/48 action permit redist-control no-subnets
# ipv6 access-list "DC-V6" address 2001:db8:9::/48 action deny redist-control all-subnets

- name: Change the action of a prefix (its subnets stay selected)
  ale.aos8.aos8_prefix_lists:
    config:
      - afi: ipv4
        prefix_lists:
          - name: CAMPUS
            entries:
              - prefix: 172.16.0.0/12
                action: deny
    state: merged

# Commands sent to the switch
# ---------------------------
# ip access-list "CAMPUS" address 172.16.0.0/12 action deny redist-control all-subnets

- name: Select only the exact route
  ale.aos8.aos8_prefix_lists:
    config:
      - afi: ipv4
        prefix_lists:
          - name: CAMPUS
            entries:
              - prefix: 172.16.0.0/12
                aggregate: false
    state: merged

# Commands sent to the switch
# ---------------------------
# ip access-list "CAMPUS" address 172.16.0.0/12 action deny redist-control no-subnets

- name: Read the prefix lists from the switch
  ale.aos8.aos8_prefix_lists:
    state: gathered

- name: Make a prefix list match the task exactly
  ale.aos8.aos8_prefix_lists:
    config:
      - afi: ipv4
        prefix_lists:
          - name: DC-SUBNETS
            entries:
              - prefix: 10.100.120.0/24
              - prefix: 10.100.140.0/24
    state: replaced

# Commands sent to the switch
# ---------------------------
# ip access-list "DC-SUBNETS" address 10.100.140.0/24 action permit redist-control no-subnets
# no ip access-list "DC-SUBNETS" address 10.100.130.0/24

- name: Keep only this prefix list, in every VRF
  ale.aos8.aos8_prefix_lists:
    config:
      - vrf: RED
        afi: ipv4
        prefix_lists:
          - name: DC-SUBNETS
            entries:
              - prefix: 10.0.0.0/8
                le: 32
    state: overridden

# Commands sent to the switch (other entries found on the switch are removed in the same way)
# -------------------------------------------------------------------------------------------
# vrf RED ip access-list "DC-SUBNETS" address 10.0.0.0/8 action permit redist-control all-subnets
# vrf RED no ip access-list "DC-SUBNETS" address 10.9.0.0/16
# no ip access-list "DC-SUBNETS"
# no ip access-list "CAMPUS"
# no ipv6 access-list "DC-V6"

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_prefix_lists:
    config:
      - vrf: default
        afi: ipv4
        prefix_lists:
          - name: DEFAULT
            entries:
              - prefix: 0.0.0.0/0
    state: rendered

# Value returned as rendered
# --------------------------
# - ip access-list "DEFAULT"
# - ip access-list "DEFAULT" address 0.0.0.0/0 action permit redist-control no-subnets

- name: Convert configuration lines into structured data
  ale.aos8.aos8_prefix_lists:
    running_config: |
      vrf RED ip access-list "A"
      vrf RED ip access-list "A" address 10.1.0.0/16 action deny redist-control all-subnets
    state: parsed

# Value returned as parsed
# ------------------------
# - vrf: RED
#   afi: ipv4
#   prefix_lists:
#     - name: A
#       entries:
#         - prefix: 10.1.0.0/16
#           action: deny
#           le: 32

- name: Remove a prefix list
  ale.aos8.aos8_prefix_lists:
    config:
      - afi: ipv4
        prefix_lists:
          - name: CAMPUS
    state: deleted

# Commands sent to the switch
# ---------------------------
# no ip access-list "CAMPUS"

- name: Remove every prefix list
  ale.aos8.aos8_prefix_lists:
    state: deleted

# Commands sent to the switch
# ---------------------------
# vrf RED no ip access-list "DC-SUBNETS"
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
    - ip access-list "DC-SUBNETS"
    - ip access-list "CAMPUS"
    - vrf RED ip access-list "DC-SUBNETS"
    - ip access-list "DC-SUBNETS" address 10.100.120.0/24 action permit redist-control no-subnets
    - ip access-list "DC-SUBNETS" address 10.100.130.0/24 action permit redist-control no-subnets
    - ip access-list "CAMPUS" address 172.16.0.0/12 action permit redist-control all-subnets
    - vrf RED ip access-list "DC-SUBNETS" address 10.0.0.0/8 action permit redist-control aggregate
    - vrf RED ip access-list "DC-SUBNETS" address 10.9.0.0/16 action deny redist-control all-subnets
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
    - vrf: RED
      afi: ipv4
      prefix_lists:
        - name: A
          entries:
            - prefix: 10.1.0.0/16
              action: deny
              le: 32
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - ip access-list "DEFAULT"
    - ip access-list "DEFAULT" address 0.0.0.0/0 action permit redist-control no-subnets
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.prefix_lists.prefix_lists import (
    PrefixListsArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.prefix_lists.prefix_lists import (
    PrefixLists,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=PrefixListsArgs.argument_spec,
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

    result = PrefixLists(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
