# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_interface

from .aos8_module import TestAos8ResourceModule


class TestAos8IpInterfaceModule(TestAos8ResourceModule):
    module = aos8_ip_interface
    fixture = "aos8_ip_interface.txt"

    def names(self, entries):
        return [(entry.get("vrf_name"), entry["if_name"]) for entry in entries]

    def test_gathered(self):
        gathered = self.run_module(state="gathered")["gathered"]
        self.assertEqual(
            self.names(gathered),
            [
                (None, "Loopback0"),
                (None, "t20"),
                (None, "t20b"),
                (None, "with space"),
                (None, "allopts"),
                (None, "svc1"),
                (None, "p4080"),
                ("RED", "r30"),
            ],
        )
        self.assertEqual(
            gathered[4],
            {
                "interface_type": "standard",
                "if_name": "allopts",
                "address": "10.24.0.1",
                "mask": "255.255.255.0",
                "admin_state": "disable",
                "vlan": 22,
                "forward": False,
                "local_proxy_arp": True,
                "encapsulation": "snap",
                "ifindex": 5,
            },
        )

    def test_gathered_data_given_back_changes_nothing(self):
        gathered = self.run_module(state="gathered")["gathered"]
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=gathered, commands=[])

    def test_parsed_management_interfaces(self):
        lines = (
            "ip interface master emp address 192.168.18.2 mask 255.255.255.0\n"
            "ip interface emp address 192.168.18.3 mask 255.255.255.0\n"
            "ip interface local chassis-id 2 address 192.168.18.4 mask 255.255.255.0\n"
        )
        parsed = self.run_module(state="parsed", running_config=lines)["parsed"]
        self.assertEqual(
            [p["interface_type"] for p in parsed], ["master_emp", "emp", "local_chassis"]
        )

    def test_merged_new(self):
        self.run_module(
            changed=True,
            config=[dict(if_name="new", address="10.0.0.1/26", vlan=40, vrf_name="RED")],
            commands=['vrf RED ip interface "new" address 10.0.0.1 mask 255.255.255.192 vlan 40'],
        )

    def test_merged_change_sends_only_the_change(self):
        self.run_module(
            changed=True,
            config=[dict(if_name="t20", admin_state="disable")],
            commands=['ip interface "t20" admin-state disable'],
        )

    def test_merged_address_keeps_the_mask(self):
        self.run_module(
            changed=True,
            config=[dict(if_name="t20", address="10.20.0.9")],
            commands=['ip interface "t20" address 10.20.0.9 mask 255.255.0.0'],
        )

    def test_same_name_in_another_vrf_is_another_interface(self):
        self.run_module(state="deleted", config=[dict(if_name="r30")], commands=[])
        self.run_module(
            changed=True,
            state="deleted",
            config=[dict(if_name="r30", vrf_name="RED")],
            commands=['vrf RED no ip interface "r30"'],
        )

    def test_existing_and_new_in_either_order(self):
        old = dict(if_name="t20", address="10.20.0.3", mask="255.255.0.0", vlan=21)
        new = dict(if_name="new", address="10.0.0.1", mask="255.255.255.0", vlan=21)
        for config in ([old, new], [new, old]):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True,
                config=config,
                commands=['ip interface "new" address 10.0.0.1 mask 255.255.255.0 vlan 21'],
            )

    def test_loopback0_is_created_again(self):
        self.run_module(
            changed=True,
            config=[dict(if_name="Loopback0", address="1.1.1.11")],
            commands=['no ip interface "Loopback0"', 'ip interface "Loopback0" address 1.1.1.11'],
        )

    def test_service_to_vlan(self):
        self.run_module(
            changed=True,
            config=[dict(if_name="svc1", vlan=50)],
            commands=[
                'no ip interface "svc1"',
                'ip interface "svc1" address 10.33.0.1 mask 255.255.255.0 vlan 50',
            ],
        )

    def test_replaced_resets_the_options(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=[dict(if_name="allopts", address="10.24.0.1", mask="255.255.255.0", vlan=22)],
            commands=['ip interface "allopts" admin-state enable forward no local-proxy-arp eth2'],
        )

    def test_replaced_without_mask_keeps_it(self):
        self.run_module(
            state="replaced",
            config=[dict(if_name="t20", address="10.20.0.3", vlan=21)],
            commands=[],
        )

    def test_replaced_without_address_creates_again(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=[dict(if_name="t20", vlan=21)],
            commands=['no ip interface "t20"', 'ip interface "t20" vlan 21'],
        )

    def test_overridden(self):
        self.run_module(
            changed=True,
            state="overridden",
            config=[dict(if_name="Loopback0", address="1.1.1.10")],
            commands=[
                'no ip interface "%s"' % name
                for name in ("t20", "t20b", "with space", "allopts", "svc1", "p4080")
            ]
            + ['vrf RED no ip interface "r30"'],
            sort=True,
        )

    def test_management_interfaces_are_never_removed(self):
        self._data = "ip interface master emp address 192.168.18.2 mask 255.255.255.0\n"
        self.run_module(state="deleted", commands=[])
        self.run_module(
            state="deleted", config=[dict(if_name="x", interface_type="master_emp")], commands=[]
        )

    def test_deleted_absent_is_idempotent(self):
        self.run_module(state="deleted", config=[dict(if_name="nothere")], commands=[])

    def test_refused_values(self):
        for bad in (
            dict(if_name="a", vlan=1, service=1),
            dict(if_name="a", address="1.1.1.1", vip_address="1.1.1.1"),
            dict(if_name='a"b'),
            dict(if_name="a", address="1.1.1.1/33"),
            dict(if_name="a", interface_type="local_chassis"),
        ):
            self.run_module(failed=True, config=[bad])

    def test_check_mode_does_not_configure(self):
        result = self.run_module_check(config=[dict(if_name="new", vlan=5)])
        self.assertEqual(result["commands"], ['ip interface "new" vlan 5'])
