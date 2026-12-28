# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_ospf_interface_area

from .aos8_module import TestAos8ResourceModule


class TestAos8IpOspfInterfaceAreaModule(TestAos8ResourceModule):
    module = aos8_ip_ospf_interface_area
    fixture = "aos8_ip_ospf_interface_area.txt"

    def entry(self, name, value, **kwargs):
        return dict(interface_name=name, area_id=value, **kwargs)

    def expected(self):
        return [
            self.entry("val 31", "0.0.0.0"),
            self.entry("val32", "0.0.0.7"),
            self.entry("red33", "0.0.0.7", vrf_name="RED"),
        ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.expected())

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.expected(), commands=[])

    def test_change(self):
        for state in ("merged", "replaced"):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True,
                state=state,
                config=[
                    self.entry("red33", "0.0.0.0", vrf_name="RED"),
                    self.entry("val 31", "0.0.0.7", default=True),
                ],
                commands=[
                    'vrf RED ip ospf interface "red33" area 0.0.0.0',
                    'ip ospf interface "val 31" area 0.0.0.7',
                ],
            )

    def test_new_interface_after_an_existing_one(self):
        self.run_module(
            changed=True,
            config=[self.entry("val 31", "0.0.0.0"), self.entry("other", "0.0.0.0")],
            commands=['ip ospf interface "other" area 0.0.0.0'],
        )

    def test_overridden(self):
        self.run_module(
            changed=True,
            state="overridden",
            config=[self.entry("val 31", "0.0.0.0"), self.entry("val32", "0.0.0.7")],
            commands=[
                'vrf RED no ip ospf interface "red33"',
                'vrf RED ip ospf interface "red33"',
            ],
        )

    def test_empty_snapshot(self):
        self._data = ""
        self.assertEqual(self.run_module(state="gathered")["gathered"], [])

    def test_deleted(self):
        line = 'ip ospf interface "val 31"'
        settings = [line + " cost 5", line + " encrypt-key 1a2b3c", line + " type point-to-point"]
        enable = line + " admin-state enable"
        self._data = self._data.replace(
            line + " area", "\n".join([enable] + settings) + "\n" + line + " area", 1
        )
        shown = [
            "no " + line,
            line,
            settings[0],
            line + " encrypt-key ********",
            settings[2],
            enable,
        ]
        from ansible_collections.ale.aos8.tests.unit.modules.utils import set_module_args

        set_module_args(dict(state="deleted", config=[dict(interface_name="val 31")]))
        self.execute_module(changed=True, commands=shown, sort=False)
        sent = self.connection.edit_config.call_args[0][0]
        self.assertEqual(sent, ["no " + line, line] + settings + [enable])

    def test_deleted_everywhere(self):
        self.run_module(
            changed=True,
            state="deleted",
            commands=[
                'no ip ospf interface "val 31"',
                'ip ospf interface "val 31"',
                'no ip ospf interface "val32"',
                'ip ospf interface "val32"',
                'vrf RED no ip ospf interface "red33"',
                'vrf RED ip ospf interface "red33"',
            ],
        )
