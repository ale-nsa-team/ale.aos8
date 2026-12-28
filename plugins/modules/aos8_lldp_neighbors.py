#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_lldp_neighbors
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_lldp_neighbors
short_description: Read the LLDP neighbors of a switch
description:
  - 'This module reads the LLDP data of an Alcatel-Lucent Enterprise OmniSwitch running AOS 8: its own
    identity, its ports and its neighbors.'
version_added: 1.2.0
author:
  - ALE Ansible Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - A neighbor gives the number of its port, for example C(1002). The C(local_port_map) read from that
    neighbor gives the name of the port.
  - The filter P(ale.aos8.aos8_lldp_links#filter) makes a list of links from this data.
options:
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the outputs of C(show lldp local-system), C(show lldp local-port) and C(show lldp remote-system)
        from the switch, in this order, separated by a line C(---SPLIT---).
    type: str
  state:
    description:
      - What the module does. It never changes the switch.
      - C(gathered) reads the switch and returns the data as RV(gathered).
      - C(parsed) converts the text given in O(running_config), returned as RV(parsed), without connecting
        to the switch.
    type: str
    choices:
      - gathered
      - parsed
    default: gathered
"""

EXAMPLES = r"""
- name: Read the LLDP neighbors of the switch
  ale.aos8.aos8_lldp_neighbors:
    state: gathered

- name: Convert command output into structured data
  ale.aos8.aos8_lldp_neighbors:
    running_config: |2
        Chassis ID                   = 00:d0:1a:c1:ab:2b,
        System Name                  = leaf2,
        Management IP Address        = 1.1.1.1,
      ---SPLIT---
      Local Port 1/1/1 LLDP Info:
        Port ID                     = 1001 (Locally assigned),
      Local Port 1/1/25A LLDP Info:
        Port ID                     = 1025 (Locally assigned),
      ---SPLIT---
      Remote LLDP nearest-bridge Agents on Local Port 1/1/1:

          Chassis 00:d0:1a:c1:ab:ff, Port 1003:
            Remote ID                   = 1,
            System Name                 = (null),
    state: parsed

# Value returned as parsed
# ------------------------
# local_chassis_id: 00:d0:1a:c1:ab:2b
# local_system_name: leaf2
# local_mgmt_ip: 1.1.1.1
# local_port_map:
#   '1001': 1/1/1
#   '1025': 1/1/25A
# neighbors:
#   - local_port: 1/1/1
#     remote_chassis_id: 00:d0:1a:c1:ab:ff
#     remote_port_id: '1003'
#     remote_system_name: null
"""

RETURN = r"""
---
gathered:
  description: The data read from the switch.
  returned: when O(state) is C(gathered)
  type: dict
  contains:
    local_chassis_id:
      description: Chassis identifier of the switch.
      type: str
    local_system_name:
      description: Name of the switch.
      type: str
    local_mgmt_ip:
      description: Management address that the switch announces, or null.
      type: str
    local_port_map:
      description: The name of each port, by its LLDP port identifier.
      type: dict
    neighbors:
      description: The neighbors, port by port. A neighbor seen by several LLDP agents of a port is
        given once.
      type: list
      elements: dict
      contains:
        local_port:
          description: Port of the switch.
          type: str
        remote_chassis_id:
          description: Chassis identifier of the neighbor.
          type: str
        remote_port_id:
          description: Port identifier given by the neighbor.
          type: str
        remote_system_name:
          description: Name of the neighbor, or null when it does not announce it.
          type: str
  sample:
    local_chassis_id: 00:d0:1a:c1:ab:2b
    local_system_name: leaf2
    local_mgmt_ip: 1.1.1.1
    local_port_map:
      '1001': 1/1/1
      '1025': 1/1/25A
    neighbors:
      - local_port: 1/1/1
        remote_chassis_id: 00:d0:1a:c1:ab:ff
        remote_port_id: '1003'
        remote_system_name: null
parsed:
  description: The data built from O(running_config), in the same format as RV(gathered).
  returned: when O(state) is C(parsed)
  type: dict
  sample:
    local_chassis_id: 00:d0:1a:c1:ab:2b
    local_system_name: leaf2
    local_mgmt_ip: 1.1.1.1
    local_port_map:
      '1001': 1/1/1
      '1025': 1/1/25A
    neighbors:
      - local_port: 1/1/1
        remote_chassis_id: 00:d0:1a:c1:ab:ff
        remote_port_id: '1003'
        remote_system_name: null
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.show import Aos8ShowModule


MAC = r"(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}"


def value(name, text):
    """The value of a line "name = value,". AOS shows "(null)" when there is none."""
    found = re.search(r"^\s*%s\s*=[ \t]*(.*?)[ \t]*,?[ \t]*$" % re.escape(name), text, re.M)
    return found.group(1) if found and found.group(1) not in ("", "(null)") else None


class LldpNeighbors(Aos8ShowModule):
    """The aos8_lldp_neighbors module"""

    COMMANDS = ("show lldp local-system", "show lldp local-port", "show lldp remote-system")

    def parse(self, system, ports, remote):
        address = value("Management IP Address", system)
        port = r"Local Port (\S+) LLDP Info:\s+Port ID\s*=\s*([^\s,]+)"
        return dict(
            local_chassis_id=(value("Chassis ID", system) or "").lower() or None,
            local_system_name=value("System Name", system),
            local_mgmt_ip=None if address == "0.0.0.0" else address,
            local_port_map=dict((number, name) for name, number in re.findall(port, ports)),
            neighbors=self._neighbors(remote),
        )

    def _neighbors(self, text):
        neighbors = []
        # the text is cut in one piece for each port, and each piece in one for each neighbor
        pieces = re.split(r"(?m)^Remote LLDP .*on Local Port (\S+?):", text)[1:]
        for local_port, piece in zip(pieces[::2], pieces[1::2]):
            chassis = re.split(r"(?m)^\s*Chassis (%s), Port (.+?):\s*$" % MAC, piece)[1:]
            for remote, port, details in zip(chassis[::3], chassis[1::3], chassis[2::3]):
                neighbor = dict(
                    local_port=local_port,
                    remote_chassis_id=remote.lower(),
                    remote_port_id=port,
                    remote_system_name=value("System Name", details),
                )
                if neighbor not in neighbors:
                    neighbors.append(neighbor)
        return neighbors


def main():
    """Main entry point for module execution"""
    LldpNeighbors().run()


if __name__ == "__main__":
    main()
