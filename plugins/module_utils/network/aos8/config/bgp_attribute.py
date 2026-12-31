# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type
"""
Common parts of the BGP resource modules
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    asplain,
)


class Aos8BgpValueBase(Aos8ResourceBase):
    """One BGP attribute, of the switch or of a neighbor, in the default VRF."""

    OPTION = None
    KEYWORD = None
    # value that AOS does not show; without one, the attribute has a removal command
    DEFAULT = None
    # the attribute is only there or not
    FLAG = False
    AS_NUMBER = False

    def normalize(self, item):
        if self.AS_NUMBER and item.get(self.OPTION) is not None:
            item = dict(item, **{self.OPTION: asplain(item[self.OPTION])})
        return item

    def line(self, item):
        raise NotImplementedError

    def value(self, item):
        value = (item or {}).get(self.OPTION, True if self.FLAG and item else None)
        return self.DEFAULT if value is None else value

    def comparable(self, item):
        return self.value(item)

    def validate(self, item):
        if self.value(item) is None:
            self._module.fail_json(msg="%s is needed" % self.OPTION)

    def set_commands(self, want, have):
        new = self.value(want)
        if new == self.value(have):
            return []
        if self.FLAG:
            if new:
                return ["%s %s" % (self.line(want), self.KEYWORD)]
            return self.removal(have) if self.value(have) else []
        return ["%s %s %s" % (self.line(want), self.KEYWORD, new)]

    def removal(self, have):
        return ["no %s %s" % (self.line(have), self.KEYWORD)]

    def delete_commands(self, have):
        if self.DEFAULT is None:
            return self.removal(have)
        return self.set_commands(dict(have, **{self.OPTION: self.DEFAULT}), have)


class Aos8BgpGlobalBase(Aos8BgpValueBase):
    """An attribute of the BGP of the switch: there is a single item."""

    def flatten(self, config):
        if isinstance(config, list) and len(config) > 1:
            self._module.fail_json(msg="config takes one entry, this setting has one value")
        return super(Aos8BgpGlobalBase, self).flatten(
            [config] if isinstance(config, dict) and config else config,
        )

    def item_key(self, item):
        return self.RESOURCE

    def line(self, item):
        return "ip bgp"


class Aos8BgpNeighborBase(Aos8BgpValueBase):
    """An attribute of BGP neighbors, which another module creates."""

    def item_key(self, item):
        return item["ip_address"]

    def line(self, item):
        return "ip bgp neighbor %s" % item["ip_address"]

    def build_commands(self, state, want, have):
        known = set(self.item_key(item) for item in have)
        new = [self.item_key(item) for item in want if self.item_key(item) not in known]
        if new and self.state not in ("rendered", "deleted") and not self._module.check_mode:
            # the neighbor must exist before its attributes are set
            snapshot = self._connection.get("show configuration snapshot bgp") or ""
            found = re.findall(r"^\s*ip bgp neighbor (\S+)", snapshot, re.M)
            missing = [address for address in new if address not in found]
            if missing:
                self._module.fail_json(
                    msg="BGP neighbor %s does not exist" % ", ".join(missing),
                )
        return super(Aos8BgpNeighborBase, self).build_commands(state, want, have)
