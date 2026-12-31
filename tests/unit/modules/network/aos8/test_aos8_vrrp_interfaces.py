# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_vrrp_interfaces

from .aos8_module import TestAos8ResourceModule


class TestAos8VrrpInterfacesModule(TestAos8ResourceModule):
    module = aos8_vrrp_interfaces
    fixture = "aos8_vrrp_interfaces.txt"

    V2 = dict(version=2, interval=100, preempt=True)
    ENTRIES = [
        dict(
            name="GW 101",
            virtual_routers=[
                dict(
                    V2,
                    vrid=11,
                    addresses=["10.1.1.1", "10.1.1.2"],
                    priority=140,
                    admin_state="enable",
                ),
                dict(
                    vrid=12,
                    priority=100,
                    version=3,
                    interval=10,
                    preempt=False,
                    accept=False,
                    admin_state="disable",
                ),
            ],
        ),
        dict(
            name="GW-103",
            virtual_routers=[
                dict(V2, vrid=13, addresses=["10.1.3.5"], priority=255, admin_state="enable")
            ],
        ),
        dict(
            name="red33",
            vrf="RED",
            virtual_routers=[
                dict(V2, vrid=11, addresses=["10.33.0.254"], priority=100, admin_state="enable")
            ],
        ),
    ]
    A = 'ip vrrp 11 interface "GW 101" '
    B = 'ip vrrp 12 interface "GW 101" '

    def setUp(self):
        super(TestAos8VrrpInterfacesModule, self).setUp()
        self.others = """
vrf create RED profile max
vrf create LOWV profile low
vrf create NOV profile max no-autoload-vrrp
ip interface "GW 101" address 10.1.1.5 mask 255.255.255.0 vlan 101 ifindex 1
ip interface "GW-103" address 10.1.3.5 mask 255.255.255.0 vlan 103 ifindex 2
"""
        self.connection.get.side_effect = lambda command, *args, **kwargs: (
            self._data if "vrrp" in command else self.others
        )

    def routers(self, *routers, **kwargs):
        return [dict(kwargs, name=kwargs.get("name", "GW 101"), virtual_routers=list(routers))]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_nothing_to_change_sends_nothing(self):
        config = self.routers(
            dict(vrid=11, addresses=["10.1.1.2"], priority=140, admin_state="enable")
        )
        self.run_module(config=config, commands=[])

    def test_change_of_an_enabled_router(self):
        config = self.routers(dict(vrid=11, priority=90, addresses=["10.1.1.3"]))
        commands = ["admin-state disable", "priority 90", "address 10.1.1.3", "admin-state enable"]
        self.run_module(changed=True, config=config, commands=[self.A + text for text in commands])

    def test_change_that_leaves_it_disabled(self):
        config = self.routers(dict(vrid=11, priority=90, admin_state="disable"))
        commands = [self.A + "admin-state disable", self.A + "priority 90"]
        self.run_module(changed=True, config=config, commands=commands)

    def test_change_of_a_disabled_router(self):
        config = self.routers(dict(vrid=12, priority=90))
        self.run_module(changed=True, config=config, commands=[self.B + "priority 90"])

    def test_version(self):
        config = self.routers(dict(vrid=12, version=2))
        self.run_module(
            changed=True, config=config, commands=[self.B + "version v2", self.B + "interval 100"]
        )
        self.connection.edit_config.reset_mock()
        config = self.routers(dict(vrid=11, version=3, interval=10))
        commands = ["admin-state disable", "version v3", "interval 10 accept", "admin-state enable"]
        self.run_module(changed=True, config=config, commands=[self.A + text for text in commands])

    def test_replaced(self):
        config = self.routers(dict(vrid=11, addresses=["10.1.1.3"]))
        commands = [
            "no " + self.B.strip(),
            self.A + "admin-state disable",
            self.A + "priority 100",
            self.A + "address 10.1.1.3",
            self.A + "no address 10.1.1.1",
            self.A + "no address 10.1.1.2",
            self.A + "admin-state enable",
        ]
        self.run_module(changed=True, state="replaced", config=config, commands=commands)

    def test_replaced_gives_every_value_to_a_new_router(self):
        self._data = ""
        config = self.routers(dict(vrid=11, version=3))
        options = ["version v3", "interval 100 priority 100 preempt accept"]
        commands = [self.A.strip()] + [self.A + text for text in options]
        self.run_module(changed=True, state="replaced", config=config, commands=commands)

    def test_replaced_without_virtual_routers(self):
        commands = ["no " + self.B.strip(), "no " + self.A.strip()]
        self.run_module(
            changed=True,
            state="replaced",
            config=[dict(name="GW 101")],
            commands=commands,
            sort=True,
        )

    def test_overridden(self):
        config = [self.ENTRIES[0]]
        commands = ['no ip vrrp 13 interface "GW-103"', 'vrf RED no ip vrrp 11 interface "red33"']
        self.run_module(changed=True, state="overridden", config=config, commands=commands)

    def test_owner_of_the_address(self):
        for state in ("merged", "replaced"):
            config = [
                dict(
                    name="GW-103",
                    virtual_routers=[dict(vrid=13, addresses=["10.1.3.5"], priority=90)],
                )
            ]
            self.run_module(state=state, config=config, commands=[])
        for state in ("merged", "replaced"):
            result = self.run_module(
                failed=True, state=state, config=self.routers(dict(vrid=11, priority=255))
            )
            self.assertIn("only for the switch", result["msg"])
        config = self.routers(dict(vrid=11, priority=255))
        self.assertIn("priority 255", self.run_module(failed=True, config=config)["msg"])

    def test_vrf(self):
        router = dict(vrid=5, addresses=["10.5.0.1"], admin_state="enable")
        line = 'vrf %s ip vrrp 5 interface "users"'
        for vrf in ("LOWV", "RED"):
            self.connection.edit_config.reset_mock()
            text = line % vrf
            commands = [text, text + " address 10.5.0.1", text + " admin-state enable"]
            if vrf != "RED":
                commands.insert(0, "vrf %s ip load vrrp" % vrf)
            config = self.routers(router, name="users", vrf=vrf)
            self.run_module(changed=True, config=config, commands=commands)
        config = self.routers(router, name="users", vrf="NOV")
        self.assertIn("without VRRP", self.run_module(failed=True, config=config)["msg"])

    def test_vrrp_already_loaded(self):
        self._data = "vrf LOWV ip load vrrp"
        config = self.routers(dict(vrid=5), name="users", vrf="LOWV")
        self.run_module(
            changed=True, config=config, commands=['vrf LOWV ip vrrp 5 interface "users"']
        )

    def test_default_vrf_by_its_name(self):
        config = self.routers(dict(vrid=11, priority=140), vrf="default")
        self.run_module(config=config, commands=[])

    def test_deleted(self):
        config = self.routers(dict(vrid=12), dict(vrid=99))
        self.run_module(
            changed=True, state="deleted", config=config, commands=["no " + self.B.strip()]
        )
        self.connection.edit_config.reset_mock()
        commands = ['vrf RED no ip vrrp 11 interface "red33"']
        config = [dict(name="red33", vrf="RED")]
        self.run_module(changed=True, state="deleted", config=config, commands=commands)
        self.connection.edit_config.reset_mock()
        self.assertEqual(len(self.run_module(changed=True, state="deleted")["commands"]), 4)

    def test_rendered(self):
        config = self.routers(dict(vrid=11, priority=255, admin_state="enable"))
        commands = [self.A.strip(), self.A + "priority 255", self.A + "admin-state enable"]
        self.assertEqual(self.run_module(state="rendered", config=config)["rendered"], commands)

    def test_refused_values(self):
        bad = [
            (dict(vrid=0), "vrid is a number"),
            (dict(vrid=11, priority=256), "priority is a number"),
            (dict(vrid=11, interval=250), "multiple of 100"),
            (dict(vrid=11, interval=10), "multiple of 100"),
            (dict(vrid=12, interval=15), "multiple of 10"),
            (dict(vrid=12, interval=4095), "multiple of 10"),
            (dict(vrid=11, accept=False), "accept needs version 3"),
            (dict(vrid=12, admin_state="enable"), "needs an address"),
            (dict(vrid=11, addresses=["10.1.1.0/24"]), "not an IPv4 address"),
        ]
        for router, text in bad:
            result = self.run_module(failed=True, config=self.routers(router))
            self.assertIn(text, result["msg"])
        for other in ("GW 101", "GW-103"):
            config = self.routers(dict(vrid=11)) + self.routers(dict(vrid=11), name=other)
            self.assertIn("given twice", self.run_module(failed=True, config=config)["msg"])
