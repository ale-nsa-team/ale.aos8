# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_bfd_interfaces config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.bfd import (
    COMMAND,
    GLOBAL,
    INTERFACE,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.objects import (
    Aos8ObjectBase,
)


class BfdInterfaces(Aos8ObjectBase):
    """The aos8_bfd_interfaces config class"""

    RESOURCE = "bfd_interfaces"
    LINE = "ip bfd interface"
    OPTIONS = INTERFACE
    WHILE_DISABLED = ("transmit", "receive", "multiplier", "echo_interval")
    timers = {}

    def build_commands(self, state, want, have):
        if self.state != "rendered":
            self.timers = dict((option.name, option.default) for option in GLOBAL[:-1])
            for line in (self._connection.get(COMMAND) or "").splitlines():
                if line.startswith("ip bfd "):
                    for option in GLOBAL[:-1]:
                        option.read(line.replace("ip bfd ", "", 1).strip(), self.timers)
        return super(BfdInterfaces, self).build_commands(state, want, have)

    def defaults(self, item):
        return self.timers
