# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_interface_rtr_port

from .aos8_module import TestAos8ResourceModule


class TestAos8IpInterfaceRtrPortModule(TestAos8ResourceModule):
    module = aos8_ip_interface_rtr_port
    fixture = "aos8_ip_interface_rtr_port.txt"

    def test_gathered(self):
        gathered = self.run_module(state="gathered")["gathered"]
        self.assertEqual(
            [entry["if_name"] for entry in gathered], ["p4080", "p4082", "p4084", "p4083"]
        )
        self.assertEqual(
            gathered[2],
            {
                "if_name": "p4084",
                "port_type": "linkagg",
                "linkagg": 7,
                "tag_mode": "untagged",
                "vlan": 4084,
                "address": "10.44.0.1",
                "mask": "255.255.255.0",
                "ifindex": 12,
            },
        )

    def test_gathered_data_given_back_changes_nothing(self):
        gathered = self.run_module(state="gathered")["gathered"]
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=gathered, commands=[])

    def test_existing_and_new_in_either_order(self):
        old = dict(if_name="p4082", vlan=4082, port="1/1/6", tag_mode="untagged")
        new = dict(if_name="new", vlan=4000, port="1/1/9", tag_mode="tagged")
        for config in ([old, new], [new, old]):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True,
                config=config,
                commands=['ip interface "new" vlan 4000 rtr-port port 1/1/9 tagged'],
            )

    def test_address_change_keeps_the_router_port(self):
        self.run_module(
            changed=True,
            config=[dict(if_name="p4080", address="10.40.0.9")],
            commands=['ip interface "p4080" address 10.40.0.9 mask 255.255.255.0'],
        )

    def test_port_to_linkagg(self):
        self.run_module(
            changed=True,
            config=[dict(if_name="p4080", linkagg=3)],
            commands=[
                'no ip interface "p4080"',
                'ip interface "p4080" address 10.40.0.1 mask 255.255.255.0 vlan 4080 rtr-port linkagg 3 untagged',
            ],
        )

    def test_overridden_leaves_other_interfaces_alone(self):
        self.run_module(
            changed=True,
            state="overridden",
            config=[dict(if_name="p4082", vlan=4082, port="1/1/6", tag_mode="untagged")],
            commands=[
                'no ip interface "p4080"',
                'no ip interface "p4084"',
                'vrf RED no ip interface "p4083"',
            ],
            sort=True,
        )

    def test_deleted_ignores_an_interface_that_is_not_a_router_port(self):
        self.run_module(state="deleted", config=[dict(if_name="t20")], commands=[])

    def test_refused_values(self):
        for bad in (
            dict(if_name="a", vlan=1, tag_mode="tagged"),
            dict(if_name="a", vlan=1, port="1/1/1"),
            dict(if_name="a", port="1/1/1", tag_mode="tagged"),
            dict(if_name="a", vlan=1, port="1/1/1", linkagg=1, tag_mode="tagged"),
            dict(if_name="a", vlan=1, port="1/1/1", port_type="linkagg", tag_mode="tagged"),
        ):
            self.run_module(failed=True, config=[bad])
