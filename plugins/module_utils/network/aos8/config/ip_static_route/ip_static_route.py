# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_static_route config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    netmask,
    quote,
)


class IpStaticRoute(Aos8ResourceBase):
    """The aos8_ip_static_route config class"""

    RESOURCE = "ip_static_route"
    HOPS = ("gateway", "null_route", "interface", "follows")
    MASKS = dict((netmask(length), length) for length in range(33))

    def normalize(self, item):
        item = dict(item)
        if item.pop("default", False) or item.get("vrf_name") == "default":
            item.pop("vrf_name", None)
        words = item["destination"].replace("/", " ").replace(" mask ", " ").split()
        length = words[1] if len(words) > 1 else "32"
        length = self.MASKS.get(length, length)
        if len(words) not in (1, 2) or netmask(length) is None:
            self._module.fail_json(msg="%s is not a valid destination" % item["destination"])
        item["destination"] = "%s/%s" % (words[0], length)
        if not item.get("null_route"):
            item.pop("null_route", None)
        if item.get("gateway") in ("null", "0.0.0.0"):
            item.pop("gateway")
            item["null_route"] = True
        return item

    def item_key(self, item):
        return self.item_scope(item) + tuple(item.get(key) for key in self.HOPS)

    def item_scope(self, item):
        return (item.get("vrf_name"), item["destination"])

    def comparable(self, item):
        return dict((key, item.get(key)) for key in ("tag", "name")), item.get("metric") or 1

    def validate(self, item):
        if len([key for key in self.HOPS if item.get(key)]) != 1:
            self._module.fail_json(
                msg="route to %s: give one of gateway, null_route, interface or follows"
                % item["destination"],
            )

    def matches_delete(self, want, have):
        if self.item_scope(want) != self.item_scope(have):
            return False
        hops = [key for key in self.HOPS if want.get(key)]
        return all(want[key] == have.get(key) for key in hops)

    def _command(self, item, remove=False):
        words = ["vrf %s" % item["vrf_name"]] if item.get("vrf_name") else []
        words.append("%sip static-route %s" % ("no " if remove else "", item["destination"]))
        if item.get("null_route"):
            words.append("gateway null")
        elif item.get("interface"):
            name = item["interface"]
            words.append("interface %s" % (quote(name) if " " in name else name))
        else:
            hop = "gateway" if item.get("gateway") else "follows"
            words.append("%s %s" % (hop, item[hop]))
        return " ".join(words)

    def set_commands(self, want, have):
        commands = []
        if have and any(have.get(key) and not want.get(key) for key in ("tag", "name")):
            # a tag or a name cannot be cleared: create the route again
            commands.extend(self.delete_commands(have))
        command = "%s metric %s" % (self._command(want), want.get("metric") or 1)
        if want.get("tag") is not None:
            command += " tag %s" % want["tag"]
        if want.get("name"):
            command += " name %s" % quote(want["name"])
        return commands + [command]

    def delete_commands(self, have):
        return [self._command(have, remove=True)]
