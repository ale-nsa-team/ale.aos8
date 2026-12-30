# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_service_spb config class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service import (
    Aos8ServiceOptionsBase,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service import COMMAND


class ServiceSpb(Aos8ServiceOptionsBase):
    """The aos8_service_spb config class"""

    RESOURCE = "service_spb"
    CREATES = True
    OPTIONS = (
        ("multicast_mode", "multicast-mode", "head-end", True),
        ("description", "description", None, False),
        ("vlan_xlation", "vlan-xlation", "disable", False),
        ("service_type", None, "e-lan", False),
        ("admin_state", "admin-state", "enable", False),
    )
    KEPT = ("vlan_xlation",)
    # services that have access points
    access_points = ()
    TYPES = {"e-line": " pseudo-wire enable", "e-tree": " e-tree enable"}

    def text(self, keyword, value):
        if keyword is None:
            return self.TYPES.get(value, " pseudo-wire disable")
        return super(ServiceSpb, self).text(keyword, value)

    def check_service(self, item):
        service = self.services.get(item["service_id"])
        if service and service["kind"] != "spb":
            values = (item["service_id"], service["kind"])
            self._module.fail_json(msg="service %s is a %s service" % values)

    def validate(self, item):
        number = item["service_id"]
        if not 1 <= number <= 32767:
            self._module.fail_json(msg="service_id %s: it goes from 1 to 32767" % number)
        for name in ("isid", "bvlan"):
            if item.get(name) is None:
                self._module.fail_json(msg="service %s needs %s" % (number, name))
        if not 256 <= item["isid"] <= 16777214:
            self._module.fail_json(msg="service %s: isid goes from 256 to 16777214" % number)
        if item.get("service_type") == "e-tree" and item.get("multicast_mode") == "tandem":
            self._module.fail_json(msg="service %s: e-tree needs multicast_mode head-end" % number)

    def build_commands(self, state, want, have):
        if state in ("overridden", "deleted"):
            data = self._connection.get(COMMAND) or ""
            numbers = re.findall(r"(?m)^\s*service (\d+) sap ", data)
            self.access_points = set(int(number) for number in numbers)
        found = dict((item["service_id"], item) for item in have)
        for item in want if state != "deleted" else []:
            current = found.get(item["service_id"])
            if not current:
                continue
            for name in ("isid", "bvlan"):
                if item.setdefault(name, current[name]) != current[name]:
                    values = (name, item["service_id"], current[name], item[name])
                    self._module.fail_json(
                        msg="%s of service %s is %s, it cannot change to %s" % values
                    )
            old = current.get("service_type", "e-lan")
            new = item.get("service_type", old if state == "merged" else "e-lan")
            if new != old and "e-tree" in (new, old):
                values = (item["service_id"], old, new)
                self._module.fail_json(
                    msg="service_type of service %s is %s, it cannot change to %s" % values
                )
        return super(ServiceSpb, self).build_commands(state, want, have)

    def set_commands(self, want, have):
        if have:
            return self.changes(want, have)
        text = " spb isid %s bvlan %s" % (want["isid"], want["bvlan"])
        return [self.command(want, text + self.options(want))]

    def changes(self, want, have):
        new, old = self.comparable(want), self.comparable(have)
        if new["service_type"] != old["service_type"] and new["service_type"] == "e-line":
            # AOS wants these two values before the type
            for name, value in (("multicast_mode", "head-end"), ("vlan_xlation", "disable")):
                if new[name] != value:
                    values = (want["service_id"], name, value)
                    self._module.fail_json(
                        msg="service %s needs %s %s to become an e-line" % values
                    )
        return super(ServiceSpb, self).changes(want, have)

    def delete_commands(self, have):
        """AOS refuses to remove a service that is enabled and that another switch also has."""
        number = have["service_id"]
        # in check mode, an earlier task may be the one that removes the access points
        if number in self.access_points and not self._module.check_mode:
            self._module.fail_json(msg="service %s has access points. Remove them first" % number)
        commands = [self.command(have, "", remove=True)]
        if have.get("admin_state") != "disable":
            commands.insert(0, self.command(have, " admin-state disable"))
        return commands
