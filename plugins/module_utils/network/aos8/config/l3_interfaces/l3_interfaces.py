# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

"""
The aos8_l3_interfaces config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    quote,
)


class L3_interfaces(Aos8ResourceBase):
    """The aos8_l3_interfaces config class"""

    RESOURCE = "l3_interfaces"
    BASE = ("address", "mask", "type", "port_id", "rtr_port")
    # option and command of each attribute, with the default value
    ATTRIBUTES = (
        ("admin_state", "admin-state %s", "enable"),
        ("local_proxy_arp", "%s", False),
        ("anycast_gateway_address", "anycast-gateway-address %s", None),
    )

    @staticmethod
    def _is_loopback(item):
        return item["name"].startswith("Loopback")

    def normalize(self, item):
        item = dict(item)
        if item.get("vrf") == "default":
            item.pop("vrf")
        if item.get("rtr_port"):
            item.setdefault("type", "rtr-port")
            item["rtr_port"] = dict({"tag_mode": "untagged"}, **item["rtr_port"])
            item["rtr_port"] = dict({"tag_mode": "untagged"}, **item["rtr_port"])
        if item.get("port_id") and not item.get("type"):
            item["type"] = "vlan"
        return item

    def item_key(self, item):
        return (item.get("vrf", "default"), item["name"])

    def comparable(self, item):
        values = dict((key, item.get(key)) for key in self.BASE)
        for name, _command, default in self.ATTRIBUTES:
            values[name] = default if item.get(name) is None else item[name]
        return values

    def validate(self, item):
        if not item.get("address"):
            self._module.fail_json(msg="address is required for interface %s" % item["name"])
        if not self._is_loopback(item):
            missing = [k for k in ("mask", "port_id") if not item.get(k)]
            if missing:
                self._module.fail_json(
                    msg="%s required for interface %s" % (", ".join(missing), item["name"]),
                )
        port = item.get("rtr_port") or {}
        if item.get("type") == "rtr-port" and (bool(port.get("port")) == bool(port.get("linkagg"))):
            self._module.fail_json(
                msg="router port %s needs either rtr_port.port or rtr_port.linkagg" % item["name"],
            )
        if item.get("anycast_gateway_address") and item.get("type") != "service":
            self._module.fail_json(
                msg="anycast_gateway_address is only for an interface with type service, not %s"
                % item["name"],
            )

    def build_commands(self, state, want, have):
        found = dict((self.item_key(item), item) for item in have)
        for item in want if state != "deleted" else []:
            current = found.get(self.item_key(item), {})
            if item.get("type") == "vlan" and current.get("type") == "rtr-port":
                # a router port also has a VLAN: a task that only gives the VLAN is about the same interface
                if item.get("port_id") == current["port_id"]:
                    item.update(type="rtr-port", rtr_port=current["rtr_port"])
            if item.get("type", current.get("type")) != current.get("type"):
                item.setdefault("rtr_port", None)
                item.setdefault("anycast_gateway_address", None)
            if state != "merged" and item.get("type") in ("vlan", None):
                for name, _command, _default in self.ATTRIBUTES:
                    if name in current:
                        item.setdefault(name, current[name])
        return super(L3_interfaces, self).build_commands(state, want, have)

    def _prefix(self, item):
        return "vrf %s " % item["vrf"] if item.get("vrf") else ""

    def set_commands(self, want, have):
        new, old = self.comparable(want), self.comparable(have or {})
        line = "%sip interface %s" % (self._prefix(want), quote(want["name"]))
        commands = []
        port = new["type"] == "rtr-port" or old["type"] == "rtr-port"
        if have and (new["type"] != old["type"] or (port and new["rtr_port"] != old["rtr_port"])):
            # AOS cannot bind an existing interface to something else
            commands, have, old = self.delete_commands(have), None, self.comparable({})
        if any(new[key] != old[key] for key in self.BASE) or not have:
            command = "%s address %s" % (line, want["address"])
            if not self._is_loopback(want):
                command += " mask %s %s" % (want["mask"], self._binding(want))
            commands.append(command)
        for name, command, _default in self.ATTRIBUTES:
            if new[name] == old[name]:
                continue
            if name == "local_proxy_arp":
                value = "local-proxy-arp" if new[name] else "no local-proxy-arp"
                commands.append("%s %s" % (line, value))
            elif new[name] is None:
                commands.append(
                    "%sno ip interface %s anycast-gateway-address"
                    % (self._prefix(want), quote(want["name"])),
                )
            else:
                commands.append("%s %s" % (line, command % new[name]))
        return commands

    @staticmethod
    def _binding(item):
        if item["type"] == "service":
            return "service %s" % item["port_id"]
        text = "vlan %s" % item["port_id"]
        port = item.get("rtr_port")
        if item["type"] == "rtr-port":
            kind = "port" if port.get("port") else "linkagg"
            text += " rtr-port %s %s %s" % (kind, port[kind], port["tag_mode"])
        return text

    def delete_commands(self, have):
        return ["%sno ip interface %s" % (self._prefix(have), quote(have["name"]))]
