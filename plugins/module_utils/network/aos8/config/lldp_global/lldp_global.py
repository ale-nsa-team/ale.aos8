# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_lldp_global config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
)


class LldpGlobal(Aos8ResourceBase):
    """The aos8_lldp_global config class

    The configuration is a single item: the options with their value.
    """

    RESOURCE = "lldp_global"
    NUMBERS = (
        ("timer", "lldp transmit interval", 30, 5, 32768),
        ("hold_multiplier", "lldp transmit hold-multiplier", 4, 2, 10),
        ("reinit", "lldp reinit delay", 2, 1, 10),
    )
    CHASSIS = "lldp nearest-bridge chassis "
    # information in the frames, with the value that AOS does not show
    TLVS = (
        ("management_address", "management management-address", False),
        ("port_description", "management port-description", False),
        ("system_capabilities", "management system-capabilities", True),
        ("system_description", "management system-description", False),
        ("system_name", "management system-name", False),
        # one command changes port-vlan and vlan-name
        ("port_vlan", "dot1 port-vlan", False),
    )

    def flatten(self, config):
        if not config:
            return []
        item = dict((k, v) for k, v in config.items() if v is not None and k != "tlv_select")
        tlvs = dict((k, v) for k, v in (config.get("tlv_select") or {}).items() if v is not None)
        names = tlvs.pop("vlan_name", None)
        if names is not None and tlvs.setdefault("port_vlan", names) != names:
            self._module.fail_json(msg="port_vlan and vlan_name must have the same value")
        item.update(tlvs)
        return [item] if item else []

    def item_key(self, item):
        return self.RESOURCE

    def _complete(self, item):
        values = dict((name, default) for name, _keyword, default, _low, _high in self.NUMBERS)
        values.update((name, default) for name, _keyword, default in self.TLVS)
        values["enabled"] = True
        values.update(item or {})
        return values

    def comparable(self, item):
        return self._complete(item)

    def validate(self, item):
        for name, _keyword, _default, low, high in self.NUMBERS:
            if item.get(name) is not None and not low <= item[name] <= high:
                self._module.fail_json(msg="%s goes from %s to %s" % (name, low, high))

    def set_commands(self, want, have):
        new, old = self._complete(want), self._complete(have)
        commands = []
        if new["enabled"] != old["enabled"]:
            commands.append(
                self.CHASSIS + "lldpdu " + ("tx-and-rx" if new["enabled"] else "disable")
            )
        for name, keyword, _default, _low, _high in self.NUMBERS:
            if new[name] != old[name]:
                commands.append("%s %s" % (keyword, new[name]))
        for name, keyword, _default in self.TLVS:
            if new[name] != old[name]:
                value = "enable" if new[name] else "disable"
                commands.append("%stlv %s %s" % (self.CHASSIS, keyword, value))
        return commands

    def delete_commands(self, have):
        return self.set_commands({}, have)
