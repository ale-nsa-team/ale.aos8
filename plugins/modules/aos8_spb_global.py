#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_spb_global
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_spb_global
short_description: Resource module to configure the SPB backbone
description:
  - This module manages the backbone VLANs (B-VLANs) and the ISIS-SPB protocol of Shortest Path Bridging
    on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.
version_added: 1.2.0
author:
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - After a change, the configuration is saved to flash with C(write memory flash-synchro), unless C(ansible_aos_write_memory_flash)
    is set to C(false). Saving needs C(ansible_command_timeout) to be 60 seconds or more.
  - The B-VLANs and their ECT identifiers must be the same on every switch of the fabric.
  - The module never disables SPB by itself, because the connection to the switch can go through the
    fabric. A task with O(config.admin_state=disable) and O(state=deleted) disable it first. Run them
    from a management network that does not use the fabric.
  - The SPB configuration is one object, so C(replaced) and C(overridden) do the same thing.
  - AOS refuses to remove a B-VLAN that has a service.
  - M(ale.aos8.aos8_spb_interfaces) manages the ports of the fabric, and M(ale.aos8.aos8_service_spb)
    the services.
  - The automatic fabric of AOS can also create B-VLANs and SPB interfaces. Disable its SPB part on
    the switches that this module manages.
options:
  config:
    description:
      - The configuration of the SPB backbone.
    type: dict
    suboptions:
      admin_state:
        description:
          - Administrative state of SPB. It needs a control B-VLAN. The default value is V(disable).
          - With O(state=replaced) and O(state=overridden), it does not change when it is left out.
        type: str
        choices:
          - enable
          - disable
      control_bvlan:
        description:
          - 'The B-VLAN that carries the ISIS-SPB messages. AOS has no default value and no command
            to remove it: it goes with its B-VLAN.'
          - AOS changes it only while SPB is disabled. The module refuses the change when SPB is enabled,
            unless the task has O(config.admin_state=disable).
          - With O(state=replaced) and O(state=overridden), it does not change when it is left out.
        type: int
      bvlans:
        description:
          - The B-VLANs. With O(state=replaced) and O(state=overridden), they do not change when this
            option is left out, and the ones that are not in the list are removed.
        type: list
        elements: dict
        suboptions:
          bvlan_id:
            description:
              - ID of the B-VLAN, from 2 to 4094.
            type: int
            required: true
          name:
            description:
              - Name of the B-VLAN. The default value is C(VLAN) and its ID.
            type: str
          admin_state:
            description:
              - Administrative state of the B-VLAN. The default value is V(enable).
            type: str
            choices:
              - enable
              - disable
          ect_id:
            description:
              - Identifier of the equal cost tree algorithm, from 1 to 16.
              - AOS takes the next free one when it is left out for a new B-VLAN, and it can then differ
                from one switch to another. For a B-VLAN that exists, it does not change when it is
                left out.
            type: int
      bridge_priority:
        description:
          - Priority of the switch in the choice of the paths, from 0 to 65535. The lowest one is preferred.
            The default value is V(32768).
        type: int
      area_address:
        description:
          - IS-IS area, as three numbers. The default value is V(0.0.0).
        type: str
      source_id:
        description:
          - SPB source identifier of the switch, as three hexadecimal numbers, or V(auto) to make it
            from the MAC address. The default value is V(auto).
        type: str
      control_address:
        description:
          - Destination address of the ISIS-SPB messages. It must be the same on every switch. The default
            value is V(alll1).
        type: str
        choices:
          - alll1
          - alll2
          - allis
      timers:
        description:
          - The timers of the protocol.
        type: dict
        suboptions:
          spf:
            description:
              - Times between two calculations of the paths, in milliseconds. A time cannot be longer
                than the longest one.
            type: dict
            suboptions:
              initial_wait:
                description:
                  - Time before the first one, from 10 to 100000. The default value is V(100).
                type: int
              second_wait:
                description:
                  - Time before the second one, from 1 to 100000. The default value is V(300).
                type: int
              max_wait:
                description:
                  - Longest time, from 1000 to 120000. The default value is V(1000).
                type: int
          lsp:
            description:
              - Times between two updates sent by the switch, in milliseconds. A time cannot be longer
                than the longest one.
            type: dict
            suboptions:
              initial_wait:
                description:
                  - Time before the first one, from 0 to 100000. The default value is V(0).
                type: int
              second_wait:
                description:
                  - Time before the second one, from 1 to 100000. The default value is V(300).
                type: int
              max_wait:
                description:
                  - Longest time, from 1000 to 120000. The default value is V(1000).
                type: int
      graceful_restart:
        description:
          - Graceful restart.
          - AOS changes it only while SPB is disabled. The module refuses the change when SPB is enabled,
            unless the task has O(config.admin_state=disable).
          - With O(state=replaced) and O(state=overridden), it does not change when it is left out.
        type: dict
        suboptions:
          enabled:
            description:
              - Enables graceful restart. The default value is V(true).
            type: bool
          helper:
            description:
              - Helps a neighbor that restarts. It needs graceful restart. The default value is V(true).
            type: bool
      rapid_lsp_converge:
        description:
          - Sends the updates on a multicast domain to converge faster. Not every OmniSwitch model has
            it.
        type: dict
        suboptions:
          enabled:
            description:
              - Enables it. The default value is V(true).
            type: bool
          isid:
            description:
              - I-SID that AOS reserves for it, from 256 to 16777214. The default value is V(16776961).
            type: int
      load_balance:
        description:
          - Shares the traffic between parallel links to the same neighbor. The default value is V(false).
          - AOS changes it only while SPB is disabled. The module refuses the change when SPB is enabled,
            unless the task has O(config.admin_state=disable).
          - With O(state=replaced) and O(state=overridden), it does not change when it is left out.
        type: bool
      overload:
        description:
          - Tells the other switches not to send transit traffic through this one, for example during
            a maintenance.
          - 'It is a state and not a configuration: AOS does not save it, and it ends when the switch
            restarts. The module reads it from C(show spb isis info).'
          - While an overload with a time limit runs, it is left out of the data that the module returns.
          - With O(state=replaced) and O(state=overridden), it does not change when it is left out.
        type: bool
      overload_on_boot:
        description:
          - The overload state after each start of the switch.
        type: dict
        suboptions:
          enabled:
            description:
              - Starts in the overload state. The default value is V(false).
            type: bool
            required: true
          timeout:
            description:
              - Time in this state, in seconds, from 60 to 1800. There is no limit when it is left out.
            type: int
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show configuration snapshot vlan spb-isis) from the switch.
    type: str
  state:
    description:
      - What the module does with the given configuration.
      - C(merged) adds the given configuration to the switch and changes only the options that are given.
      - C(replaced) makes the configuration match the task. The options that are left out go back to
        their default value, except the ones that say otherwise, and the B-VLANs that are not in the
        task are removed.
      - C(overridden) does the same as C(replaced).
      - C(deleted) removes the given B-VLANs and puts the given options back to their default value.
        Without O(config), it disables SPB, puts every option back to its default value and removes
        every B-VLAN.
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
- name: Configure the SPB backbone
  ale.aos8.aos8_spb_global:
    config:
      admin_state: enable
      control_bvlan: 4001
      bvlans:
        - bvlan_id: 4001
          ect_id: 1
        - bvlan_id: 4002
          ect_id: 2
    state: merged

# Commands sent to the switch
# ---------------------------
# spb bvlan 4001
# spb isis bvlan 4001 ect-id 1
# spb bvlan 4002
# spb isis bvlan 4002 ect-id 2
# spb isis control-bvlan 4001
# spb isis admin-state enable

- name: Change settings while SPB is enabled
  ale.aos8.aos8_spb_global:
    config:
      bridge_priority: 100
      area_address: 49.0.1
      control_address: allis
      timers:
        spf:
          initial_wait: 200
          second_wait: 500
          max_wait: 2000
      overload_on_boot:
        enabled: true
        timeout: 300
    state: merged

# Commands sent to the switch
# ---------------------------
# spb isis bridge-priority 100
# spb isis area-address 49.0.1
# spb isis control-address allis
# spb isis spf-wait initial-wait 200 second-wait 500 max-wait 2000
# spb isis overload-on-boot timeout 300

- name: Put the switch in the overload state before a maintenance
  ale.aos8.aos8_spb_global:
    config:
      overload: true
    state: merged

# Commands sent to the switch
# ---------------------------
# spb isis overload

- name: End the overload state
  ale.aos8.aos8_spb_global:
    config:
      overload: false
    state: merged

# Commands sent to the switch
# ---------------------------
# no spb isis overload

- name: Disable SPB and change what AOS changes only then
  ale.aos8.aos8_spb_global:
    config:
      admin_state: disable
      control_bvlan: 4002
      load_balance: true
      graceful_restart:
        enabled: true
        helper: false
    state: merged

# Commands sent to the switch
# ---------------------------
# spb isis admin-state disable
# spb isis control-bvlan 4002
# spb isis graceful-restart helper disable
# spb isis load-balance

- name: Enable SPB again
  ale.aos8.aos8_spb_global:
    config:
      admin_state: enable
    state: merged

# Commands sent to the switch
# ---------------------------
# spb isis admin-state enable

- name: Add a B-VLAN with a name, and change the other settings
  ale.aos8.aos8_spb_global:
    config:
      bvlans:
        - bvlan_id: 4003
          name: bb three
          admin_state: disable
          ect_id: 5
      source_id: 00-2a-1d
      rapid_lsp_converge:
        enabled: false
        isid: 5001
      timers:
        lsp:
          initial_wait: 100
          second_wait: 400
          max_wait: 2000
    state: merged

# Commands sent to the switch
# ---------------------------
# spb bvlan 4003 admin-state disable name "bb three"
# spb isis bvlan 4003 ect-id 5
# spb isis source-id 0-2a-1d
# spb isis lsp-wait initial-wait 100 second-wait 400 max-wait 2000
# spb isis rapid-lsp-converge admin-state disable
# spb isis rapid-lsp-converge isid 5001
# spb isis rapid-lsp-converge admin-state disable

- name: Read the configuration from the switch
  ale.aos8.aos8_spb_global:
    state: gathered

- name: Put some settings back to their default value and remove a B-VLAN
  ale.aos8.aos8_spb_global:
    config:
      bvlans:
        - bvlan_id: 4003
      area_address: 49.0.1
      rapid_lsp_converge:
        isid: 5001
    state: deleted

# Commands sent to the switch
# ---------------------------
# spb isis area-address 0.0.0
# spb isis rapid-lsp-converge isid 16776961
# spb isis rapid-lsp-converge admin-state disable
# no spb bvlan 4003

- name: Make the configuration match the task (what AOS changes only while SPB is disabled stays)
  ale.aos8.aos8_spb_global:
    config:
      bvlans:
        - bvlan_id: 4002
          name: blue
        - bvlan_id: 4004
          admin_state: enable
          ect_id: 4
      bridge_priority: 200
      control_address: alll2
      timers:
        spf:
          max_wait: 3000
      overload_on_boot:
        enabled: true
    state: replaced

# Commands sent to the switch
# ---------------------------
# spb bvlan 4002 name "blue"
# spb bvlan 4004
# spb isis bvlan 4004 ect-id 4
# spb isis bridge-priority 200
# spb isis source-id auto
# spb isis control-address alll2
# spb isis spf-wait initial-wait 100 second-wait 300 max-wait 3000
# spb isis lsp-wait
# spb isis rapid-lsp-converge admin-state enable
# no spb bvlan 4001
# no spb isis overload-on-boot
# spb isis overload-on-boot

- name: Keep the B-VLANs, and only this setting
  ale.aos8.aos8_spb_global:
    config:
      control_address: alll1
      area_address: 1.1.1
    state: overridden

# Commands sent to the switch
# ---------------------------
# spb isis bridge-priority 32768
# spb isis area-address 1.1.1
# spb isis control-address alll1
# spb isis spf-wait
# no spb isis overload-on-boot

- name: Show the commands without connecting to the switch
  ale.aos8.aos8_spb_global:
    config:
      admin_state: enable
      control_bvlan: 4001
      bvlans:
        - bvlan_id: 4001
          ect_id: 1
      load_balance: true
    state: rendered

# Value returned as rendered
# --------------------------
# - spb bvlan 4001
# - spb isis bvlan 4001 ect-id 1
# - spb isis control-bvlan 4001
# - spb isis load-balance
# - spb isis admin-state enable

- name: Convert configuration lines into structured data
  ale.aos8.aos8_spb_global:
    running_config: |
      spb bvlan 4001-4002 admin-state enable
      spb isis bvlan 4001 ect-id 1
      spb isis bvlan 4002 ect-id 2
      spb isis control-bvlan 4001
      spb isis admin-state enable
    state: parsed

# Value returned as parsed
# ------------------------
# admin_state: enable
# bvlans:
#   - bvlan_id: 4001
#     admin_state: enable
#     ect_id: 1
#   - bvlan_id: 4002
#     admin_state: enable
#     ect_id: 2
# control_bvlan: 4001

- name: Remove the SPB backbone
  ale.aos8.aos8_spb_global:
    state: deleted

# Commands sent to the switch
# ---------------------------
# spb isis admin-state disable
# spb isis area-address 0.0.0
# spb isis graceful-restart
# no spb bvlan 4004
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
    - spb bvlan 4001
    - spb isis bvlan 4001 ect-id 1
    - spb bvlan 4002
    - spb isis bvlan 4002 ect-id 2
    - spb isis control-bvlan 4001
    - spb isis admin-state enable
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
    admin_state: enable
    bvlans:
      - bvlan_id: 4001
        admin_state: enable
        ect_id: 1
      - bvlan_id: 4002
        admin_state: enable
        ect_id: 2
    control_bvlan: 4001
rendered:
  description: The commands for the given configuration.
  returned: when O(state) is C(rendered)
  type: list
  elements: str
  sample:
    - spb bvlan 4001
    - spb isis bvlan 4001 ect-id 1
    - spb isis control-bvlan 4001
    - spb isis load-balance
    - spb isis admin-state enable
"""

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.spb_global.spb_global import (
    SpbGlobalArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.spb_global.spb_global import (
    SpbGlobal,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=SpbGlobalArgs.argument_spec,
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

    result = SpbGlobal(module).execute_module()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
