# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_vrf config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8ResourceBase,
)


class Vrf(Aos8ResourceBase):
    """The aos8_vrf config class"""

    RESOURCE = "vrf"
    # attributes set at creation, with the value AOS uses when they are left out
    FIXED = (("profile", "max"), ("no_autoload_vrrp", False))

    def item_key(self, item):
        return item["vrf_name"]

    def validate(self, item):
        name = item["vrf_name"]
        if not name or name != "".join(name.split()):
            self._module.fail_json(msg="vrf_name must not be empty or contain spaces: '%s'" % name)

    def set_commands(self, want, have):
        name = want["vrf_name"]
        if want.get("default") or name == "default":
            # the default VRF always exists and has nothing to configure
            return []
        if have:
            self._refuse_change(want, have)
            return []
        if not want.get("create", True):
            if self.state == "rendered":
                return []
            self._module.fail_json(msg="VRF %s does not exist and create is false" % name)
        command = "vrf create %s profile %s" % (name, want.get("profile") or "max")
        if want.get("no_autoload_vrrp") and want.get("profile") != "low":
            command += " no-autoload-vrrp"
        # the switch enters the new VRF: go back to the default one
        return [command, "vrf default"]

    def _refuse_change(self, want, have):
        for key, default in self.FIXED:
            if key == "no_autoload_vrrp" and have.get("profile") == "low":
                continue
            current = have.get(key, default)
            if want.get(key) is not None and want[key] != current:
                self._module.fail_json(
                    msg="VRF %s exists with %s %s, which AOS cannot change. Remove the VRF first: "
                    "everything configured in it is removed too" % (want["vrf_name"], key, current),
                )

    def delete_commands(self, have):
        return ["no vrf %s" % have["vrf_name"]]
