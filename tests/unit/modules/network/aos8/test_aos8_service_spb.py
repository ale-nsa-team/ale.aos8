# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_service_spb

from .aos8_module import TestAos8ResourceModule


class TestAos8ServiceSpbModule(TestAos8ResourceModule):
    module = aos8_service_spb
    fixture = "aos8_service_spb.txt"

    ENTRIES = [
        dict(service_id=100, isid=10100, bvlan=4001, admin_state="enable"),
        dict(
            service_id=101,
            isid=10101,
            bvlan=4001,
            multicast_mode="tandem",
            description="spb: admin-state disable",
            vlan_xlation="enable",
            admin_state="disable",
        ),
        dict(
            service_id=110,
            isid=10110,
            bvlan=4002,
            vlan_xlation="enable",
            service_type="e-line",
            admin_state="enable",
        ),
        dict(service_id=120, isid=10120, bvlan=4001, service_type="e-tree", admin_state="enable"),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_multicast_mode_of_a_service_that_is_disabled(self):
        config = [dict(service_id=101, multicast_mode="head-end")]
        commands = ["service 101 multicast-mode head-end"]
        self.run_module(changed=True, config=config, commands=commands)

    def test_replaced_keeps_the_vlan_translation(self):
        config = [dict(service_id=101, admin_state="disable", multicast_mode="tandem")]
        commands = ["no service 101 description"]
        self.run_module(changed=True, state="replaced", config=config, commands=commands)

    def test_replaced_changes_the_type(self):
        commands = ["service 110 pseudo-wire disable"]
        config = [dict(service_id=110)]
        self.run_module(changed=True, state="replaced", config=config, commands=commands)

    def test_overridden_leaves_other_types(self):
        commands = ["no service 120", "service 120 admin-state disable", "no service 101"]
        config = [self.ENTRIES[0], self.ENTRIES[2]]
        self.run_module(
            changed=True, state="overridden", config=config, commands=commands, sort=True
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(service_id=130)], commands=[])
        config = [dict(service_id=100)]
        commands = ["service 100 admin-state disable", "no service 100"]
        self.run_module(changed=True, state="deleted", config=config, commands=commands)

    def test_a_service_with_access_points_stays(self):
        self._data += "service 110 sap port 1/1/7:0\n"
        for args in (dict(state="deleted"), dict(state="overridden", config=self.ENTRIES[:1])):
            result = self.run_module(failed=True, **args)
            self.assertEqual(result["msg"], "service 110 has access points. Remove them first")
        self.run_module_check(state="deleted")

    def test_refused_values(self):
        for bad in (
            dict(service_id=130, isid=300, bvlan=4001),
            dict(service_id=9, bvlan=4001),
            dict(service_id=9, isid=255, bvlan=4001),
            dict(service_id=32768, isid=300, bvlan=4001),
            dict(service_id=100, isid=300),
            dict(service_id=100, bvlan=4002),
            dict(service_id=100, service_type="e-tree"),
            dict(service_id=120, service_type="e-lan"),
            dict(service_id=101, service_type="e-line"),
            dict(service_id=100, service_type="e-line", vlan_xlation="enable"),
            dict(
                service_id=9, isid=300, bvlan=4001, service_type="e-tree", multicast_mode="tandem"
            ),
        ):
            self.run_module(failed=True, config=[bad])
        self.run_module(failed=True, state="replaced", config=[dict(service_id=120)])
