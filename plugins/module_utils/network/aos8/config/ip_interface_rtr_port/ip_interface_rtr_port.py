# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_interface_rtr_port config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    netmask,
    quote,
)


class IpInterfaceRtrPort(Aos8ResourceBase):
    """The aos8_ip_interface_rtr_port config class"""

    RESOURCE = "ip_interface_rtr_port"
    BINDING = ("vlan", "port", "linkagg", "tag_mode")

    def normalize(self, item):
        item = dict(item)
        if item.pop("default", False) or item.get("vrf_name") == "default":
            item.pop("vrf_name", None)
        if "/" in item.get("address", ""):
            item["address"], prefix = item["address"].split("/", 1)
            item.setdefault("mask", prefix)
        if item.get("mask", "").isdigit():
            prefix = item["mask"]
            item["mask"] = netmask(prefix)
            if not item["mask"]:
                self._module.fail_json(msg="%s is not a valid prefix length" % prefix)
        return item

    def item_key(self, item):
        return (item.get("vrf_name"), item["if_name"])

    def comparable(self, item):
        return dict((key, item.get(key)) for key in self.BINDING + ("address", "mask"))

    def validate(self, item):
        name = item["if_name"]
        if not name.strip() or '"' in name:
            self._module.fail_json(msg="if_name must not be empty or contain quotes")
        kinds = [key for key in ("port", "linkagg") if item.get(key) is not None]
        if len(kinds) != 1 or item.get("vlan") is None or not item.get("tag_mode"):
            self._module.fail_json(
                msg="router port %s needs vlan, tag_mode and either port or linkagg" % name,
            )
        if item.get("port_type") and item["port_type"] != kinds[0]:
            self._module.fail_json(
                msg="router port %s: port_type does not match %s" % (name, kinds[0])
            )

    def build_commands(self, state, want, have):
        if state == "merged":
            # a new port or link aggregate replaces the one found on the switch
            current = dict((self.item_key(item), item) for item in have)
            for item in want:
                found = current.get(self.item_key(item), {})
                for new, old in (("port", "linkagg"), ("linkagg", "port")):
                    if item.get(new) is not None and found.get(old) is not None:
                        item.setdefault(old, None)
                        item.setdefault("port_type", new)
        return super(IpInterfaceRtrPort, self).build_commands(state, want, have)

    def _command(self, item, remove=False):
        prefix = "vrf %s " % item["vrf_name"] if item.get("vrf_name") else ""
        return "%s%sip interface %s" % (prefix, "no " if remove else "", quote(item["if_name"]))

    def _address(self, item):
        return "".join(" %s %s" % (key, item[key]) for key in ("address", "mask") if item.get(key))

    def set_commands(self, want, have):
        if have:
            same = all(want.get(key) == have.get(key) for key in self.BINDING)
            if same and not want.get("mask"):
                want = dict(want, mask=have.get("mask"))
                if want.get("address") == have.get("address"):
                    return []
            if same and want.get("address"):
                return [self._command(want) + self._address(want)]
            return self.delete_commands(have) + self.set_commands(want, None)
        kind = "port" if want.get("port") is not None else "linkagg"
        return [
            "%s%s vlan %s rtr-port %s %s %s"
            % (
                self._command(want),
                self._address(want),
                want["vlan"],
                kind,
                want[kind],
                want["tag_mode"],
            ),
        ]

    def delete_commands(self, have):
        return [self._command(have, remove=True)]
