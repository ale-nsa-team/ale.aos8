# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_anycast_gateway_mac

from .aos8_module import TestAos8ResourceModule


class TestAos8IpAnycastGatewayMacModule(TestAos8ResourceModule):
    module = aos8_ip_anycast_gateway_mac
    fixture = "aos8_ip_anycast_gateway_mac.txt"

    ENTRIES = [
        dict(vrf_name="RED", mac_type="manual", mac_address="00:00:5e:00:01:02"),
        dict(vrf_name="BLUE", mac_type="auto"),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_other_forms_of_an_address(self):
        self.run_module(config=[dict(vrf_name="RED", mac_address="00-00-5E-00-01-02")], commands=[])

    def test_change(self):
        for state in ("merged", "replaced"):
            self.connection.edit_config.reset_mock()
            commands = [
                "vrf RED ip anycast-gateway-mac auto",
                "ip anycast-gateway-mac 00:00:5e:00:01:09",
            ]
            config = [dict(vrf_name="RED", mac_type="auto"), dict(mac_address="00:00:5e:00:01:09")]
            self.run_module(changed=True, state=state, config=config, commands=commands)

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(vrf_name="GREEN")], commands=[])
        commands = ["vrf RED no ip anycast-gateway-mac"]
        self.run_module(
            changed=True, state="deleted", config=[dict(vrf_name="RED")], commands=commands
        )

    def test_refused_values(self):
        for bad in (
            dict(vrf_name="X"),
            dict(mac_type="manual"),
            dict(mac_type="auto", mac_address="00:00:5e:00:01:09"),
        ):
            self.run_module(failed=True, config=[bad])
