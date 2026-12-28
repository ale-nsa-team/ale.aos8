# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_interface_anycast_gateway_address

from .aos8_module import TestAos8ResourceModule


class TestAos8IpInterfaceAnycastGatewayAddressModule(TestAos8ResourceModule):
    module = aos8_ip_interface_anycast_gateway_address
    fixture = "aos8_ip_interface_anycast_gateway_address.txt"

    ENTRY = dict(if_name="irb 100", vrf_name="RED", anycast_gateway_address="10.100.0.254")

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], [self.ENTRY])

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=[self.ENTRY], commands=[])

    def test_change(self):
        for state in ("merged", "replaced"):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True,
                state=state,
                config=[
                    dict(self.ENTRY, anycast_gateway_address="10.100.0.9"),
                    dict(if_name="irb110", vrf_name="RED", anycast_gateway_address="10.110.0.254"),
                ],
                commands=[
                    'vrf RED ip interface "irb 100" anycast-gateway-address 10.100.0.9',
                    'vrf RED ip interface "irb110" anycast-gateway-address 10.110.0.254',
                ],
            )

    def test_deleted(self):
        self.run_module(
            state="deleted", config=[dict(if_name="irb110", vrf_name="RED")], commands=[]
        )
        commands = ['vrf RED no ip interface "irb 100" anycast-gateway-address']
        self.run_module(changed=True, state="deleted", commands=commands)

    def test_refused_interfaces(self):
        for bad, message in (
            (dict(if_name="irb 100"), "does not exist in the VRF default"),
            (dict(if_name="irb", vrf_name="RED"), "does not exist"),
            (dict(if_name="v30", vrf_name="RED"), "not bound to a service"),
            (dict(if_name="vlan20"), "not bound to a service"),
        ):
            result = self.run_module(
                failed=True, config=[dict(bad, anycast_gateway_address="1.1.1.1")]
            )
            self.assertIn(message, result["msg"])

    def test_address_is_needed(self):
        self.run_module(failed=True, config=[dict(if_name="irb110", vrf_name="RED")])
