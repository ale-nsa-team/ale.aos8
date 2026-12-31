# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
What the config classes of the service modules share
"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type


import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
    quote,
    vrf_prefix,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service import (
    COMMAND,
    Aos8ServiceFactsBase,
    words,
)


class Aos8ServiceBase(Aos8ResourceBase):
    """Services, and what belongs to a service.

    AOS accepts a command only in the VRF of the service, so that VRF is read from the
    switch. It also refuses some changes while the service is enabled.
    """

    # the module creates the services itself
    CREATES = False
    services = {}

    def normalize(self, item):
        item = dict(item)
        name = item.pop("vrf", None) or item.pop("vrf_name", None)
        if name and name != "default" and not item.get("default") and not item.get("vrf_default"):
            item["vrf_name"] = name
        item.pop("default", None)
        item.pop("vrf_default", None)
        return item

    def item_key(self, item):
        return item["service_id"]

    def read_services(self):
        reader = Aos8ServiceFactsBase.__new__(Aos8ServiceFactsBase)
        pattern = r"(?P<kind>vxlan vnid|vpls vplsid|spb isid|l2gre vpnid|vpws \S+) (?P<number>\S+)(?P<text>.*)"
        services = {}
        for entry in reader.lines(pattern, self._connection.get(COMMAND) or ""):
            state = words(entry.get("text", ""), {"admin-state": "admin_state"}).get("admin_state")
            entry.update(kind=entry["kind"].split()[0], enabled=state != "disable")
            services[entry["service_id"]] = entry
        return services

    def to_the_access_ports(self):
        """The services with a value of proxy ARP that the modules do not manage.

        It is not in the facts, but the module must know that it is not the default value.
        """
        if self.state == "rendered":
            return []
        reader = Aos8ServiceFactsBase.__new__(Aos8ServiceFactsBase)
        lines = reader.lines(
            "proxy-arp arp-suppression towards-network", self._connection.get(COMMAND) or ""
        )
        return [entry["service_id"] for entry in lines]

    def build_commands(self, state, want, have):
        if self.state != "rendered":
            self.services = self.read_services()
            for item in want if self.state != "deleted" else []:
                self.check_service(item)
        return super(Aos8ServiceBase, self).build_commands(state, want, have)

    def check_service(self, item):
        number, name = item["service_id"], item.get("vrf_name")
        service = self.services.get(number)
        if service and name and name != service.get("vrf_name"):
            values = (number, service.get("vrf_name", "default"), name)
            self._module.fail_json(msg="service %s is in the VRF %s, not in %s" % values)
        # in check mode, an earlier task may be the one that creates the service
        if not service and not self.CREATES and not self._module.check_mode:
            self._module.fail_json(msg="service %s does not exist" % number)

    def own_vrf(self, item, name):
        """Whether the VRF is the one of the service, whose routes it always announces."""
        service = self.services.get(item["service_id"], item)
        return name == service.get("vrf_name", "default")

    def command(self, item, text, remove=False):
        """A command for a service, in the VRF of the service."""
        prefix = vrf_prefix(self.services.get(item["service_id"], item))
        return "%s%sservice %s%s" % (prefix, "no " if remove else "", item["service_id"], text)

    def _send(self, commands, shown):
        super(Aos8ServiceBase, self)._send(commands, shown)
        pattern = r"(?:vrf \S+ )?(no )?service (\d+) redist source-vrf (\S+)"
        removed = {}
        for match in (re.match(pattern, command) for command in commands):
            if match:
                removed[match.group(2, 3)] = bool(match.group(1))
        removed = [entry for entry, gone in removed.items() if gone]
        snapshot = (self._connection.get(COMMAND) or "") if removed else ""
        for number, name in removed:
            # the name of the default VRF is left out
            source = "" if name == "default" else re.escape(name)
            line = r"service %s redist source-vrf %s\s+(?:all-routes|route-map)" % (number, source)
            if re.search(line, snapshot):
                self._module.warn(
                    "The service %s still announces the routes of the VRF %s. "
                    "The service needs an IP interface for this change." % (number, name),
                )

    def while_disabled(self, item, commands):
        """The commands, with the service disabled during the change."""
        service = self.services.get(item["service_id"])
        if not commands or not service or not service["enabled"]:
            return commands
        state = " admin-state %s"
        return (
            [self.command(item, state % "disable")]
            + commands
            + [self.command(item, state % "enable")]
        )


class Aos8ServiceOptionsBase(Aos8ServiceBase):
    """A service described by a list of options that change one by one."""

    # name of the option, keyword of AOS, default value, refused while the service is enabled
    OPTIONS = ()
    # options that keep their value when they are left out of a task with replaced or overridden
    KEPT = ()

    def comparable(self, item):
        return dict((name, item.get(name, default)) for name, _key, default, _off in self.OPTIONS)

    def build_commands(self, state, want, have):
        if state in ("replaced", "overridden"):
            found = dict((self.item_key(item), item) for item in have)
            for item in want:
                current = found.get(self.item_key(item), {})
                for name in self.KEPT:
                    if name in current:
                        item.setdefault(name, current[name])
        return super(Aos8ServiceOptionsBase, self).build_commands(state, want, have)

    def text(self, keyword, value):
        return " %s %s" % (keyword, quote(value) if keyword == "description" else value)

    def options(self, want):
        """The options that differ from the default values, as one text."""
        new = self.comparable(want)
        return "".join(
            self.text(keyword, new[name])
            for name, keyword, default, _off in self.OPTIONS
            if new[name] != default
        )

    def changes(self, want, have):
        """One command for each option that changes."""
        new, old = self.comparable(want), self.comparable(have or {})
        commands, disabled = [], False
        for name, keyword, _default, off in self.OPTIONS:
            if new[name] == old[name] or name == "admin_state":
                continue
            disabled = disabled or off
            if new[name] is None:
                commands.append(self.command(want, " " + keyword, remove=True))
            else:
                commands.append(self.command(want, self.text(keyword, new[name])))
        if disabled:
            commands = self.while_disabled(want, commands)
        if "admin_state" in new and new["admin_state"] != old["admin_state"]:
            if disabled and new["admin_state"] == "disable":
                commands.pop()
            else:
                commands.append(self.command(want, " admin-state %s" % new["admin_state"]))
        return commands
