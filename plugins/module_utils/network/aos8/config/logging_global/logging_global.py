# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_logging_global config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
)


class LoggingGlobal(Aos8ResourceBase):
    """The aos8_logging_global config class

    The configuration is a single item: the level of the console, which AOS calls off when
    it is disabled.
    """

    RESOURCE = "logging_global"
    DEFAULT = "info"
    # enabled in the task, without a severity
    ENABLED = "enabled"

    def flatten(self, config):
        console = (config or {}).get("console") or {}
        state, severity = console.get("state"), console.get("severity")
        if state == "disabled":
            if severity:
                self._module.fail_json(msg="severity cannot be given when the console is disabled")
            severity = "off"
        elif state == "enabled" and not severity:
            severity = self.ENABLED
        return [{"level": severity}] if severity else []

    def item_key(self, item):
        return self.RESOURCE

    def build_commands(self, state, want, have):
        level = have[0]["level"] if have else self.DEFAULT
        for item in want:
            if item["level"] == self.ENABLED:
                # merged keeps the level of a console that shows messages
                item["level"] = level if state == "merged" and level != "off" else self.DEFAULT
        return super(LoggingGlobal, self).build_commands(state, want, have)

    def set_commands(self, want, have):
        old = have["level"] if have else self.DEFAULT
        return ["swlog console level %s" % want["level"]] if want["level"] != old else []

    def delete_commands(self, have):
        return self.set_commands({"level": self.DEFAULT}, have)
