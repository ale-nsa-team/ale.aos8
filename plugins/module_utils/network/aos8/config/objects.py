# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
"""
Named objects with a list of options, in any VRF
"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type


from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    quote,
    vrf_prefix,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.options import option_commands


class Aos8ObjectBase(Aos8ResourceBase):
    """A subclass gives the start of the command, and the options of the object."""

    LINE = None
    OPTIONS = ()
    # options that change only while the object is disabled
    WHILE_DISABLED = ()

    def normalize(self, item):
        name = item.pop("vrf", None)
        return dict(item, vrf_name=None if name == "default" else name)

    def item_key(self, item):
        return (item["vrf_name"], item["name"])

    def defaults(self, item):
        """Default values that depend on other options or on other settings."""
        return {}

    def complete(self, item):
        return dict(self.defaults(item), **dict((k, v) for k, v in item.items() if v is not None))

    def comparable(self, item):
        item = self.complete(item)
        return dict((option.name, option.value(item)) for option in self.OPTIONS)

    def line(self, item, remove=""):
        return "%s%s%s %s" % (vrf_prefix(item), remove, self.LINE, quote(item["name"]))

    def set_commands(self, want, have):
        line = self.line(want)
        new = self.complete(want)
        old = self.complete(have) if have else self.defaults(want)
        if not have:
            return [line] + option_commands(self.OPTIONS, line, new, old)
        names = [option.name for option in self.OPTIONS if option.value(new) != option.value(old)]
        if old.get("admin_state") != "enable" or not set(names).intersection(self.WHILE_DISABLED):
            return option_commands(self.OPTIONS, line, new, old)
        options = [option for option in self.OPTIONS if option.name != "admin_state"]
        commands = [line + " admin-state disable"] + option_commands(options, line, new, old)
        return commands + (
            [line + " admin-state enable"] if new.get("admin_state") == "enable" else []
        )

    def delete_commands(self, have):
        return [self.line(have, "no ")]
