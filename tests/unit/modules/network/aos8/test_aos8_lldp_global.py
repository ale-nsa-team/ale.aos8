# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_lldp_global

from .aos8_module import TestAos8ResourceModule


class TestAos8LldpGlobalModule(TestAos8ResourceModule):
    module = aos8_lldp_global
    fixture = "aos8_lldp_global.txt"

    CONFIG = dict(
        enabled=True,
        timer=40,
        tlv_select=dict(
            management_address=True,
            port_description=True,
            system_capabilities=False,
            system_name=True,
            port_vlan=True,
            vlan_name=True,
        ),
    )
    CHASSIS = "lldp nearest-bridge chassis "

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.CONFIG)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.CONFIG, commands=[])

    def test_merged(self):
        self.run_module(config=dict(hold_multiplier=4), commands=[])
        self.run_module(
            changed=True,
            config=dict(tlv_select=dict(vlan_name=False, system_description=True)),
            commands=[
                self.CHASSIS + "tlv management system-description enable",
                self.CHASSIS + "tlv dot1 port-vlan disable",
            ],
        )

    def test_deleted(self):
        self.run_module(
            changed=True,
            state="deleted",
            commands=[
                "lldp transmit interval 30",
                self.CHASSIS + "tlv management management-address disable",
                self.CHASSIS + "tlv management port-description disable",
                self.CHASSIS + "tlv management system-capabilities enable",
                self.CHASSIS + "tlv management system-name disable",
                self.CHASSIS + "tlv dot1 port-vlan disable",
            ],
        )

    def test_default_configuration(self):
        self._data = "! LLDP:\n"
        self.assertEqual(self.run_module(state="gathered")["gathered"], {})
        self.run_module(state="deleted", commands=[])
        self.run_module(state="replaced", config=dict(enabled=True, timer=30), commands=[])

    def test_refused_values(self):
        for bad in (
            dict(timer=4),
            dict(hold_multiplier=11),
            dict(reinit=0),
            dict(tlv_select=dict(port_vlan=True, vlan_name=False)),
        ):
            self.run_module(failed=True, config=bad)
