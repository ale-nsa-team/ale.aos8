# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_service_vpls config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service import (
    Aos8ServiceOptionsBase,
)


class ServiceVpls(Aos8ServiceOptionsBase):
    """The aos8_service_vpls config class"""

    RESOURCE = "service_vpls"
    CREATES = True
    OPTIONS = (
        ("service_mtu", "service-mtu", 1500, False),
        ("description", "description", None, False),
        ("stats", "stats", "disable", False),
        ("admin_state", "admin-state", "enable", False),
    )
    FIXED = (("vpls_id", None), ("signaling", None), ("ve_id", None), ("service_mtu", 1500))

    def check_service(self, item):
        service = self.services.get(item["service_id"])
        if service and service["kind"] != "vpls":
            values = (item["service_id"], service["kind"])
            self._module.fail_json(msg="service %s is a %s service" % values)

    def validate(self, item):
        number = item["service_id"]
        for name in ("vpls_id", "signaling") + (
            ("ve_id",) if item.get("signaling") == "bgp" else ()
        ):
            if item.get(name) is None:
                self._module.fail_json(msg="service %s needs %s" % (number, name))

    def build_commands(self, state, want, have):
        found = dict((item["service_id"], item) for item in have)
        for item in want if state != "deleted" else []:
            current = found.get(item["service_id"])
            for name, default in self.FIXED if current else ():
                old = current.get(name, default)
                if old is not None and item.setdefault(name, old) != old:
                    values = (name, item["service_id"], old, item[name])
                    self._module.fail_json(
                        msg="%s of service %s is %s, it cannot change to %s" % values
                    )
        return super(ServiceVpls, self).build_commands(state, want, have)

    def set_commands(self, want, have):
        if have:
            return self.changes(want, have)
        signaling = want["signaling"]
        if signaling == "bgp":
            signaling += " ve-id %s" % want["ve_id"]
        text = " vpls vplsid %s signaling %s" % (want["vpls_id"], signaling)
        return [self.command(want, text + self.options(want))]

    def delete_commands(self, have):
        return [self.command(have, "", remove=True)]
