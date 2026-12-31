# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The filter plugin file for aos8_lldp_links
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
name: aos8_lldp_links
short_description: Make a list of links from LLDP data
version_added: 1.2.0
author:
  - ALE Ansible Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
description:
  - Takes the data that M(ale.aos8.aos8_lldp_neighbors) returns for one switch and gives one dictionary
    for each link.
  - A neighbor that is the switch itself is left out.
options:
  _input:
    description:
      - The data of one switch.
    type: dict
    required: true
"""

EXAMPLES = r"""
- name: Make a list of the links of every switch
  ansible.builtin.set_fact:
    links: "{{ lldp_data | map('ale.aos8.aos8_lldp_links') | flatten }}"
"""

RETURN = r"""
---
_value:
  description:
    - The links. Each one has the keys C(device_a_chassis), C(device_a_port), C(device_b_chassis) and
      C(device_b_port).
  type: list
  elements: dict
"""


def aos8_lldp_links(data):
    """One dictionary for each neighbor, except when the switch sees itself."""
    data = data or {}
    local = data.get("local_chassis_id") or ""
    return [
        dict(
            device_a_chassis=local,
            device_a_port=neighbor.get("local_port") or "",
            device_b_chassis=neighbor.get("remote_chassis_id") or "",
            device_b_port=neighbor.get("remote_port_id") or "",
        )
        for neighbor in data.get("neighbors") or []
        if neighbor.get("remote_chassis_id") != local
    ]


class FilterModule(object):
    """The filters of this file"""

    def filters(self):
        return {"aos8_lldp_links": aos8_lldp_links}
