# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_service_igmp_mld_proxy config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service import (
    Aos8ServiceBase,
)


class ServiceIgmpMldProxy(Aos8ServiceBase):
    """The aos8_service_igmp_mld_proxy config class"""

    RESOURCE = "service_igmp_mld_proxy"
    OPTIONS = ("igmp_proxy", "mld_proxy", "smet_capability")

    def comparable(self, item):
        if item.get("igmp_mld_proxy") != "enable":
            return None
        values = dict((name, item.get(name, "enable")) for name in self.OPTIONS)
        return dict(values, multihome=item.get("smet_on_multihome", "df"))

    def validate(self, item):
        if not item.get("igmp_mld_proxy"):
            self._module.fail_json(msg="service %s needs igmp_mld_proxy" % item["service_id"])

    def set_commands(self, want, have):
        new, old = self.comparable(want), self.comparable(have or {})
        if new is None:
            return self.delete_commands(have) if old else []
        commands = []
        if old and new["multihome"] != old["multihome"]:
            commands, old = self.delete_commands(have), None
        if not old:
            # the proxy is enabled first, then its other options are set
            text = " igmp-mld-proxy enable smet-on-multihome %s" % new["multihome"]
            commands.append(self.command(want, text))
            old = dict.fromkeys(self.OPTIONS, "enable")
        if any(new[name] != old[name] for name in self.OPTIONS):
            text = "".join(" %s %s" % (name.replace("_", "-"), new[name]) for name in self.OPTIONS)
            commands.append(self.command(want, " igmp-mld-proxy enable" + text))
        return commands

    def delete_commands(self, have):
        return [self.command(have, " igmp-mld-proxy disable")]
