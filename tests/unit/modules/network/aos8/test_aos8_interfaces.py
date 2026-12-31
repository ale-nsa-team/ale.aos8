# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_interfaces

from .aos8_module import TestAos8ResourceModule


class TestAos8InterfacesModule(TestAos8ResourceModule):
    module = aos8_interfaces
    fixture = "aos8_interfaces.txt"

    ENTRIES = [
        dict(name="1/1/5", description="to spine 1", mtu=9216, negotiate_auto=False),
        dict(
            name="1/1/27A",
            description="to_spine2",
            enabled=False,
            speed="max 1000",
            duplex="half",
        ),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_default_values_change_nothing(self):
        config = [dict(name="1/1/9", enabled=True, speed="auto", mtu=9216, description="")]
        for state in ("merged", "replaced"):
            self.run_module(state=state, config=config, commands=[])

    def test_replaced(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=[dict(name="1/1/5", mtu=1518)],
            commands=[
                'interfaces port 1/1/5 alias ""',
                "interfaces port 1/1/5 autoneg enable",
                "interfaces port 1/1/5 max-frame-size 1518",
            ],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(name="1/1/9")], commands=[])
        self.run_module(
            changed=True,
            state="deleted",
            commands=[
                'interfaces port 1/1/5 alias ""',
                "interfaces port 1/1/5 autoneg enable",
                'interfaces port 1/1/27A alias ""',
                "interfaces port 1/1/27A duplex auto",
                "interfaces port 1/1/27A speed auto",
                "interfaces port 1/1/27A admin-state enable",
            ],
        )

    def test_refused_values(self):
        for bad in (dict(description="a" * 65), dict(mtu=1517), dict(mtu=9217)):
            self.run_module(failed=True, config=[dict(bad, name="1/1/5")])

    def test_order_of_the_speed(self):
        base = "interfaces port 1/1/9 "
        config = dict(name="1/1/9", speed="1000", duplex="full", negotiate_auto=False)
        self.run_module(
            changed=True,
            config=[config],
            commands=[base + "autoneg disable", base + "duplex full", base + "speed 1000"],
        )
        self._data = "\n".join(
            [base + "speed 1000", base + "duplex full", base + "autoneg disable"]
        )
        self.connection.edit_config.reset_mock()
        self.run_module(
            changed=True,
            config=[dict(config, speed="100", duplex="half")],
            commands=[base + "speed 100", base + "duplex half"],
        )
        self.connection.edit_config.reset_mock()
        self.run_module(
            changed=True,
            state="deleted",
            config=[dict(name="1/1/9")],
            commands=[base + "autoneg enable"],
        )
        self.connection.edit_config.reset_mock()
        # the speed cannot be auto while the negotiation is disabled: AOS clears it when the
        # negotiation is enabled
        self.run_module(
            changed=True,
            state="replaced",
            config=[dict(name="1/1/9", duplex="full", negotiate_auto=False)],
            commands=[base + "autoneg enable", base + "autoneg disable", base + "duplex full"],
        )

    def test_speed_that_the_port_has_by_itself(self):
        base = "interfaces port 1/1/25A "
        status = " 1/1/25A     en    en     -      -       -     -     100000   Full     -     AUTO  en   dis"
        self.connection.get.side_effect = lambda command: (
            status if command == "show interfaces 1/1/25A status" else self._data
        )
        config = [dict(name="1/1/25A", speed="100000")]
        for state in ("merged", "replaced"):
            self.run_module(state=state, config=config, commands=[])
        commands = [base + "speed 40000"]
        config = [dict(name="1/1/25A", speed="40000")]
        self.run_module(changed=True, config=config, commands=commands)
