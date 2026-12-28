# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_interface config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    netmask,
    quote,
)


class IpInterface(Aos8ResourceBase):
    """The aos8_ip_interface config class"""

    RESOURCE = "ip_interface"
    DEFAULTS = {
        "admin_state": "enable",
        "forward": True,
        "local_proxy_arp": False,
        "encapsulation": "eth2",
        "primary": False,
    }
    REPLACE_DEFAULTS = DEFAULTS
    # attributes AOS has no command to remove from an existing interface
    BINDING = ("address", "vip_address", "vlan", "service", "mapped_cvlan")
    COMPARED = BINDING + ("mask",) + tuple(DEFAULTS)
    SWITCHES = (
        ("forward", "forward"),
        ("local_proxy_arp", "local-proxy-arp"),
        ("primary", "primary"),
    )

    # ---- items -----------------------------------------------------------------
    def normalize(self, item):
        item = dict(item)
        if item.pop("default", False) or item.get("vrf_name") == "default":
            item.pop("vrf_name", None)
        kind = item.get("interface_type", "standard")
        if kind == "emp":
            item["if_name"] = "emp"
        elif kind == "master_emp":
            item["if_name"] = "master emp"
        elif kind == "local_chassis":
            if not item.get("chassis_id"):
                self._module.fail_json(msg="chassis_id is required for the local_chassis interface")
            item["if_name"] = "local chassis-id %s" % item["chassis_id"]
        for key in ("address", "vip_address"):
            if "/" in item.get(key, ""):
                item[key], prefix = item[key].split("/", 1)
                item.setdefault("mask", prefix)
        if item.get("mask", "").isdigit():
            prefix = item["mask"]
            item["mask"] = netmask(prefix)
            if not item["mask"]:
                self._module.fail_json(msg="%s is not a valid prefix length" % prefix)
        return item

    def item_key(self, item):
        return (item.get("vrf_name"), item["if_name"])

    def is_protected(self, item):
        return item.get("interface_type", "standard") != "standard"

    def comparable(self, item):
        values = dict(self.DEFAULTS, **dict((k, v) for k, v in item.items() if v is not None))
        return dict((key, values.get(key)) for key in self.COMPARED)

    def validate(self, item):
        name = item["if_name"]
        if not name.strip() or '"' in name:
            self._module.fail_json(msg="if_name must not be empty or contain quotes")
        for pair in (("vlan", "service"), ("address", "vip_address")):
            if all(item.get(key) is not None for key in pair):
                self._module.fail_json(
                    msg="%s and %s cannot be used together on interface %s" % (pair + (name,)),
                )

    def build_commands(self, state, want, have):
        if state == "merged":
            # a new binding replaces the one found on the switch
            current = dict((self.item_key(item), item) for item in have)
            for item in want:
                found = current.get(self.item_key(item), {})
                for key, other in (("vlan", "service"), ("address", "vip_address")):
                    for new, old in ((key, other), (other, key)):
                        if item.get(new) is not None and found.get(old) is not None:
                            item.setdefault(old, None)
        return super(IpInterface, self).build_commands(state, want, have)

    # ---- commands --------------------------------------------------------------
    def _command(self, item, options="", remove=False):
        words = ["vrf %s" % item["vrf_name"]] if item.get("vrf_name") else []
        words.append("no ip interface" if remove else "ip interface")
        words.append(item["if_name"] if self.is_protected(item) else quote(item["if_name"]))
        return " ".join(words + ([options] if options else []))

    def _options(self, want, have):
        new = self.comparable(want)
        old = self.comparable(have or {})
        changed = [key for key in self.COMPARED if new[key] is not None and new[key] != old[key]]
        words = []
        if "address" in changed or "vip_address" in changed or "mask" in changed:
            for key in ("address", "vip_address", "mask"):
                if new[key] is not None:
                    words.append("%s %s" % (key.replace("_", "-"), new[key]))
        if "admin_state" in changed:
            words.append("admin-state %s" % new["admin_state"])
        for key in ("vlan", "service", "mapped_cvlan"):
            if key in changed:
                words.append("%s %s" % (key.replace("_", "-"), new[key]))
        for key, text in self.SWITCHES:
            if key in changed:
                words.append(text if new[key] else "no %s" % text)
        if "encapsulation" in changed:
            words.append(new["encapsulation"])
        return " ".join(words)

    def set_commands(self, want, have):
        if have and not self.is_protected(want):
            lost = [
                key for key in self.BINDING if have.get(key) is not None and want.get(key) is None
            ]
            moved = want["if_name"] == "Loopback0" and want.get("address") != have.get("address")
            if lost or moved:
                return self.delete_commands(have) + self.set_commands(want, None)
        options = self._options(want, have)
        if have and not options:
            return []
        return [self._command(want, options)]

    def delete_commands(self, have):
        return [self._command(have, remove=True)]
