#
# (c) 2016 Red Hat Inc.
#
# This file is part of Ansible
#
# Ansible is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Ansible is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Ansible.  If not, see <http://www.gnu.org/licenses/>.
#
from __future__ import absolute_import, division, print_function


__metaclass__ = type

import re

from ansible.utils.display import Display
from ansible_collections.ansible.netcommon.plugins.plugin_utils.terminal_base import TerminalBase

display = Display()


class TerminalModule(TerminalBase):
    terminal_stdout_re = [re.compile(rb"[\r\n]?[\w\+\-\.:\/\[\]]+(?:\([^\)]+\)){0,3}(?:[>#]) ?$")]

    terminal_stderr_re = [
        # every AOS error is reported on its own line as "ERROR: <reason>"
        # a line that starts with "WARNING: " is not an error: AOS applied the command
        re.compile(rb"(?:^|[\r\n])ERROR: ", re.I),
        re.compile(rb"Command authorization failed"),
        re.compile(rb"connection timed out", re.I),
    ]

    terminal_config_prompt = re.compile(r"^.+[>#\$]$")

    def on_open_shell(self):
        prompt = self._get_prompt()
        if prompt is None:
            return
