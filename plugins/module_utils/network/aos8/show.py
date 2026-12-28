# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
Reads the output of show commands, for the modules that never change the switch
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible.module_utils.basic import AnsibleModule
from ansible.module_utils.connection import Connection


SEPARATOR = "\n---SPLIT---\n"


class Aos8ShowModule(object):
    """A module with the states gathered and parsed.

    A child class gives COMMANDS, and parse(), which receives one text for each command.
    """

    COMMANDS = ()
    # number of texts that running_config needs, when the last commands are optional
    NEEDED = None
    OPTIONS = {}

    def __init__(self):
        self._module = AnsibleModule(
            argument_spec=dict(
                self.OPTIONS,
                running_config=dict(type="str"),
                state=dict(type="str", choices=["gathered", "parsed"], default="gathered"),
            ),
            required_if=[["state", "parsed", ["running_config"]]],
            supports_check_mode=True,
        )

    def parse(self, *texts):
        raise NotImplementedError

    def read(self):
        connection = Connection(self._module._socket_path)
        return [connection.get(command) for command in self.COMMANDS]

    def run(self):
        if self._module.params["state"] == "gathered":
            self._module.exit_json(changed=False, gathered=self.parse(*self.read()))
        texts = self._module.params["running_config"].replace("\r\n", "\n").split(SEPARATOR)
        needed = self.NEEDED or len(self.COMMANDS)
        if not needed <= len(texts) <= len(self.COMMANDS):
            self._module.fail_json(
                msg="running_config must hold the output of %s, separated by a line ---SPLIT---"
                % ", ".join(self.COMMANDS)
            )
        texts += [""] * (len(self.COMMANDS) - len(texts))
        self._module.exit_json(changed=False, parsed=self.parse(*texts))
