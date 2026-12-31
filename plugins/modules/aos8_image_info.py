#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for aos8_image_info
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: aos8_image_info
short_description: List the AOS image files of a switch
description:
  - This module lists the image files in a flash directory of an Alcatel-Lucent Enterprise OmniSwitch
    running AOS 8, with their release and their size.
version_added: 1.2.0
author:
  - ALE Ansible Team (@ale-nsa-team)
  - Mathias Guillemot (@mathias-gt)
notes:
  - Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
  - This module works with connection C(ansible.netcommon.network_cli).
  - The release comes from C(show microcode), which AOS only gives for the working and certified directories.
    In another directory it is empty.
options:
  directory:
    description:
      - Flash directory to read.
    type: str
    default: /flash/working
  running_config:
    description:
      - Text to convert into structured data. Only used with O(state=parsed).
      - Give the output of C(show microcode working) from the switch.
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
- name: List the images of the working directory
  ale.aos8.aos8_image_info:
    state: gathered

- name: List the images of another directory
  ale.aos8.aos8_image_info:
    directory: /flash/certified

- name: Convert command output into structured data
  ale.aos8.aos8_image_info:
    running_config: |2
         /flash/working
         Package           Release                 Size      Description         Secure Boot
      -----------------+-------------------------+--------+---------------------+------------
      Nos.img           8.10.302.R03              80683008 Alcatel-Lucent OS         No
    state: parsed

# Value returned as parsed
# ------------------------
# directory: /flash/working
# images:
#   - filename: Nos.img
#     release: 8.10.302.R03
#     size_bytes: 80683008
#     full_path: /flash/working/Nos.img
"""

RETURN = r"""
---
gathered:
  description: The data read from the switch.
  returned: when O(state) is C(gathered)
  type: dict
  contains:
    directory:
      description: The directory that was read.
      type: str
    images:
      description: The image files.
      type: list
      elements: dict
      contains:
        filename:
          description: Name of the file.
          type: str
        release:
          description: AOS release of the file.
          type: str
        size_bytes:
          description: Size of the file in bytes, or null when the switch does not show it.
          type: int
        full_path:
          description: Path of the file on the switch.
          type: str
  sample:
    directory: /flash/working
    images:
      - filename: Nos.img
        release: 8.10.302.R03
        size_bytes: 80683008
        full_path: /flash/working/Nos.img
parsed:
  description: The data built from O(running_config), in the same format as RV(gathered).
  returned: when O(state) is C(parsed)
  type: dict
  sample:
    directory: /flash/working
    images:
      - filename: Nos.img
        release: 8.10.302.R03
        size_bytes: 80683008
        full_path: /flash/working/Nos.img
"""

import re

from ansible.module_utils.connection import Connection, ConnectionError

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.show import Aos8ShowModule


class ImageInfo(Aos8ShowModule):
    """The aos8_image_info module"""

    COMMANDS = ("show microcode working",)
    OPTIONS = dict(directory=dict(type="str", default="/flash/working"))
    PACKAGE = r"(?m)^\s*(\S+\.img)\s+(\d+(?:\.\w+){2,3}\.R\d+)(?:\s+\S*@\S*)?\s+(\d+|-+)"
    # -rw-r--r--    1 root     root      80683008 Jan  1  2026 Nos.img
    FILE = r"(?m)^-\S+\s+\d+\s+\S+\s+\S+\s+(\d+)\s.*?(\S+\.img)\s*$"

    @property
    def directory(self):
        return self._module.params["directory"].rstrip("/")

    def read(self):
        if not re.match(r"/flash(/[\w.-]+)*$", self.directory) or ".." in self.directory:
            self._module.fail_json(msg="directory must be a path under /flash")
        connection = Connection(self._module._socket_path)
        name = self.directory.rpartition("/")[2]
        packages = ""
        if self.directory in ("/flash/working", "/flash/certified"):
            packages = connection.get("show microcode %s" % name)
        try:
            files = connection.get("ls -l %s" % self.directory)
        except ConnectionError as exc:
            if not packages:
                self._module.fail_json(msg="cannot read %s: %s" % (self.directory, exc))
            files = ""
        if "No such file" in files:
            self._module.fail_json(msg="%s does not exist" % self.directory)
        return [packages + "\n" + files]

    def parse(self, text):
        files = dict((name, int(size)) for size, name in re.findall(self.FILE, text))
        releases = {}
        for name, release, size in re.findall(self.PACKAGE, text):
            releases[name] = release
            files.setdefault(name, int(size) if size.isdigit() else None)
        images = [
            dict(
                filename=name,
                release=releases.get(name, ""),
                size_bytes=files[name],
                full_path="%s/%s" % (self.directory, name),
            )
            for name in sorted(files)
        ]
        return dict(directory=self._module.params["directory"], images=images)


def main():
    """Main entry point for module execution"""
    ImageInfo().run()


if __name__ == "__main__":
    main()
