#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_config_backup
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_config_backup
short_description: Read what describes a configuration backup
description:
  - This module reads the AOS versions, the running directory and the certify status of an Alcatel-Lucent
    Enterprise OmniSwitch running AOS 8. They describe a backup of its configuration.
  - It does not make the backup. Create the snapshot with M(ale.aos8.aos8_command) and the command C(configuration
    snapshot all), and copy the file with M(ansible.netcommon.net_get).
version_added: 1.2.0
author:
  - ALE Ansible Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
options:
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the outputs of C(show microcode), C(show microcode working), C(show microcode certified),
        C(show running-directory) and C(show system) from the switch, in this order, separated by a
        line C(---SPLIT---).
      - The last one is optional.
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
- name: Read what describes a backup of the switch
  ale.aos8.aos8_config_backup:
    state: gathered

- name: Convert command output into structured data
  ale.aos8.aos8_config_backup:
    running_config: |2
         /flash/working
         Package           Release                 Size      Description         Secure Boot
      -----------------+-------------------------+--------+---------------------+------------
      Kaos.img          8.11.162.R01 relman@ba1a  -------- Alcatel-Lucent OS         No
      ---SPLIT---
         /flash/working
         Package           Release                 Size      Description         Secure Boot
      -----------------+-------------------------+--------+---------------------+------------
      Kaos.img          8.11.162.R01 relman@ba1a  -------- Alcatel-Lucent OS         No
      ---SPLIT---
         /flash/working
         Package           Release                 Size      Description         Secure Boot
      -----------------+-------------------------+--------+---------------------+------------
      Kaos.img          8.11.162.R01 relman@ba1a  -------- Alcatel-Lucent OS         No
      ---SPLIT---
      CONFIGURATION STATUS
        Running CMM              : MASTER-PRIMARY,
        Running configuration    : WORKING,
        Certify/Restore Status   : CERTIFY NEEDED
      SYNCHRONIZATION STATUS
        Running Configuration    : NOT SYNCHRONIZED
      ---SPLIT---
      System:
        Description:  Alcatel-Lucent Enterprise OS687024-SIM 8.11.162.R01 GA, August 19, 2026.,
    state: parsed

# Value returned as parsed
# ------------------------
# aos_version: 8.11.162.R01
# working_version: 8.11.162.R01
# certified_version: 8.11.162.R01
# platform: OS687024-SIM
# running_directory: working
# certify_status: not_certified
# synchronize_status: NOT SYNCHRONIZED
# snapshot_path: /flash/netbox_backup.snap
"""

RETURN = r"""
---
gathered:
  description: The data read from the switch.
  returned: when O(state) is C(gathered)
  type: dict
  contains:
    aos_version:
      description: AOS version that is loaded.
      type: str
    working_version:
      description: AOS version of the working directory.
      type: str
    certified_version:
      description: AOS version of the certified directory.
      type: str
    platform:
      description: Model of the switch.
      type: str
    running_directory:
      description: Directory the switch started from, in lower case, or C(unknown).
      type: str
    certify_status:
      description: C(certified) when the certified directory is up to date, else C(not_certified). It
        is C(unknown) when the switch does not show it.
      type: str
    synchronize_status:
      description: Synchronization status, as the switch shows it.
      type: str
    snapshot_path:
      description: Path of the snapshot file that ALE's backup playbooks use. The module does not create
        it.
      type: str
  sample:
    aos_version: 8.11.162.R01
    working_version: 8.11.162.R01
    certified_version: 8.11.162.R01
    platform: OS687024-SIM
    running_directory: working
    certify_status: not_certified
    synchronize_status: NOT SYNCHRONIZED
    snapshot_path: /flash/netbox_backup.snap
parsed:
  description: The data built from O(running_config), in the same format as RV(gathered).
  returned: when O(state) is C(parsed)
  type: dict
  sample:
    aos_version: 8.11.162.R01
    working_version: 8.11.162.R01
    certified_version: 8.11.162.R01
    platform: OS687024-SIM
    running_directory: working
    certify_status: not_certified
    synchronize_status: NOT SYNCHRONIZED
    snapshot_path: /flash/netbox_backup.snap
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.show import Aos8ShowModule


def search(pattern, text, default=""):
    found = re.search(pattern, text, re.M)
    return found.group(1) if found else default


class ConfigBackup(Aos8ShowModule):
    """The aos8_config_backup module"""

    COMMANDS = (
        "show microcode",
        "show microcode working",
        "show microcode certified",
        "show running-directory",
        "show system",
    )
    NEEDED = 4
    RELEASE = r"\s(\d+(?:\.\w+){2,3}\.R\d+)\b"
    MODEL = r"\b(OS\d{4}[\w-]*)"

    def parse(self, loaded, working, certified, directory, system):
        status = search(r"^\s*Certify/Restore Status\s*:\s*([^,\r\n]+)", directory).strip().upper()
        # a switch with two CMMs shows the state of the flash first
        synchronization = directory.partition("SYNCHRONIZATION STATUS")[2]
        pattern = r"^\s*(?:Flash Between CMMs|Running Configuration)\s*:\s*([^,\r\n]+)"
        return dict(
            aos_version=search(self.RELEASE, loaded),
            working_version=search(self.RELEASE, working),
            certified_version=search(self.RELEASE, certified),
            platform=search(self.MODEL, loaded) or search(self.MODEL, system),
            running_directory=search(
                r"^\s*Running configuration\s*:\s*([^\s,]+)", directory, "unknown"
            ).lower(),
            certify_status=(
                "certified" if status == "CERTIFIED" else "not_certified" if status else "unknown"
            ),
            synchronize_status=search(pattern, synchronization).strip(),
            snapshot_path="/flash/netbox_backup.snap",
        )


def main():
    """Main entry point for module execution"""
    ConfigBackup().run()


if __name__ == "__main__":
    main()
