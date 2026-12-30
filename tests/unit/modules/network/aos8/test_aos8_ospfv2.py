# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ospfv2

from .aos8_module import TestAos8ResourceModule


class TestAos8Ospfv2Module(TestAos8ResourceModule):
    module = aos8_ospfv2
    fixture = "aos8_ospfv2.txt"

    def test_gathered(self):
        result = self.run_module(state="gathered")
        self.assertEqual(
            result["gathered"],
            {
                "admin_state": "enable",
                "areas": [
                    {
                        "area_id": "0.0.0.0",
                        "interfaces": [{"interface": "int_10", "admin_state": "enable"}],
                    }
                ],
            },
        )

    def test_merged_idempotent(self):
        self.run_module(
            config=dict(
                admin_state="enable",
                areas=[
                    dict(
                        area_id="0.0.0.0",
                        interfaces=[dict(interface="int_10", admin_state="enable")],
                    )
                ],
            ),
            commands=[],
        )

    def test_merged_new_interface_and_area(self):
        self.run_module(
            changed=True,
            config=dict(
                areas=[
                    dict(
                        area_id="0.0.0.1",
                        interfaces=[dict(interface="int_20", admin_state="enable")],
                    )
                ]
            ),
            commands=[
                "ip ospf area 0.0.0.1",
                'ip ospf interface "int_20"',
                'ip ospf interface "int_20" area 0.0.0.1',
                'ip ospf interface "int_20" admin-state enable',
            ],
        )

    def test_merged_on_switch_without_ospf_loads_it_first(self):
        self._data = "! OSPF:"
        self.run_module(
            changed=True,
            config=dict(admin_state="enable", areas=[dict(area_id="0.0.0.0")]),
            commands=["ip load ospf", "ip ospf area 0.0.0.0", "ip ospf admin-state enable"],
        )

    def test_config_without_values(self):
        self.run_module(config=dict(areas=[]), commands=[])

    def test_merged_admin_state(self):
        self.run_module(
            changed=True,
            config=dict(admin_state="disable"),
            commands=["ip ospf admin-state disable"],
        )

    def test_replaced_removes_what_is_not_listed(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=dict(admin_state="enable", areas=[dict(area_id="0.0.0.0")]),
            commands=['no ip ospf interface "int_10"'],
        )

    def test_overridden_moves_interface_to_another_area(self):
        self.run_module(
            changed=True,
            state="overridden",
            config=dict(
                admin_state="enable",
                areas=[
                    dict(
                        area_id="0.0.0.1",
                        interfaces=[dict(interface="int_10", admin_state="enable")],
                    )
                ],
            ),
            commands=[
                "ip ospf area 0.0.0.1",
                'ip ospf interface "int_10" area 0.0.0.1',
                "no ip ospf area 0.0.0.0",
            ],
        )

    def test_deleted_all(self):
        self.run_module(
            changed=True,
            state="deleted",
            commands=[
                "ip ospf admin-state disable",
                'no ip ospf interface "int_10"',
                "no ip ospf area 0.0.0.0",
            ],
        )

    def test_rendered(self):
        result = self.run_module(
            state="rendered",
            config=dict(
                admin_state="enable",
                areas=[dict(area_id="0.0.0.0", interfaces=[dict(interface="int_10")])],
            ),
        )
        self.assertEqual(
            result["rendered"],
            [
                "ip load ospf",
                "ip ospf area 0.0.0.0",
                'ip ospf interface "int_10"',
                'ip ospf interface "int_10" area 0.0.0.0',
                "ip ospf admin-state enable",
            ],
        )

    def test_other_options_and_vrfs(self):
        self._data += """
ip ospf spf-timer delay 1
ip ospf bfd-state enable
ip ospf area 0.0.0.3
ip ospf area 0.0.0.3 type stub
ip ospf area 0.0.0.3 summary disable
vrf RED ip load ospf
vrf RED ip ospf area 0.0.0.0
vrf RED ip ospf interface "to site b"
vrf RED ip ospf interface "to site b" area 0.0.0.0
"""
        found = self.run_module(state="gathered")["gathered"]
        self.assertEqual(found["timers"], {"spf": {"delay": 1}})
        self.assertIs(found["bfd"], True)
        self.assertEqual(found["areas"][1], dict(area_id="0.0.0.3", type="stub", summary="disable"))
        members = [dict(interface="to site b", admin_state="disable")]
        areas = [dict(area_id="0.0.0.0", interfaces=members)]
        self.assertEqual(found["vrfs"], [dict(vrf="RED", admin_state="disable", areas=areas)])
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=found, commands=[])
        # a task written before these options existed leaves them as they are
        interfaces = [dict(interface="int_10", admin_state="enable")]
        areas = [dict(area_id="0.0.0.0", interfaces=interfaces), dict(area_id="0.0.0.3")]
        self.run_module(
            state="overridden", config=dict(admin_state="enable", areas=areas), commands=[]
        )
        self.run_module(
            changed=True,
            state="deleted",
            config=dict(vrfs=[dict(vrf="RED")]),
            commands=[
                'vrf RED no ip ospf interface "to site b"',
                "vrf RED no ip ospf area 0.0.0.0",
            ],
        )

    def test_new_vrf_loads_ospf(self):
        self.run_module(
            changed=True,
            config=dict(vrfs=[dict(vrf="RED", admin_state="enable")]),
            commands=["vrf RED ip load ospf", "vrf RED ip ospf admin-state enable"],
        )

    REDIST = "ip redist static into ospf "

    def with_redistribution(self):
        self._data += """
ip redist static into ospf all-routes admin-state enable
ip redist static into ospf route-map "R 1" admin-state disable
ip redist static into rip all-routes admin-state enable
vrf RED ip load ospf
vrf RED ip redist import into ospf route-map "R1" admin-state enable
vrf BLUE ip redist import into ospf all-routes admin-state enable
"""
        return self.run_module(state="gathered")["gathered"]

    def test_redistribution(self):
        found = self.with_redistribution()
        self.assertEqual(
            found["redistribute"],
            [
                dict(protocol="static", admin_state="enable"),
                dict(protocol="static", route_map="R 1", admin_state="disable"),
            ],
        )
        entry = dict(protocol="import", route_map="R1", admin_state="enable")
        self.assertEqual(
            found["vrfs"], [dict(vrf="RED", admin_state="disable", redistribute=[entry])]
        )
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=found, commands=[])
        # left out: it stays
        config = dict(admin_state=found["admin_state"], areas=found["areas"])
        self.run_module(state="overridden", config=config, commands=[])

    def test_merged_redistribution(self):
        self.with_redistribution()
        entries = [dict(protocol="static", route_map="R 1", admin_state="enable")]
        self.run_module(
            changed=True,
            config=dict(redistribute=entries + [dict(protocol="bgp")]),
            commands=[
                self.REDIST + 'route-map "R 1" admin-state enable',
                "ip redist bgp into ospf all-routes admin-state enable",
            ],
        )

    def test_removal_for_every_route_keeps_the_route_maps(self):
        found = self.with_redistribution()
        entries = [
            dict(protocol="static", route_map="R 1", admin_state="disable"),
            dict(protocol="static", route_map="R2"),
        ]
        self.run_module(
            changed=True,
            state="replaced",
            config=dict(found, redistribute=entries),
            commands=[
                "no " + self.REDIST + "all-routes",
                self.REDIST + 'route-map "R 1" admin-state disable',
                self.REDIST + 'route-map "R2" admin-state enable',
            ],
        )

    def test_no_redistribution(self):
        found = self.with_redistribution()
        self.run_module(
            changed=True,
            state="overridden",
            config=dict(found, redistribute=[], vrfs=[dict(vrf="RED", redistribute=[])]),
            commands=[
                "no " + self.REDIST + "all-routes",
                'vrf RED no ip redist import into ospf route-map "R1"',
            ],
            sort=True,
        )

    def test_default_metric(self):
        self._data += """
ip ospf area 0.0.0.1
ip ospf area 0.0.0.1 type stub
no ip ospf area 0.0.0.1 default-metric 0
ip ospf area 0.0.0.2
ip ospf area 0.0.0.2 type nssa
ip ospf area 0.0.0.2 default-metric 0
ip ospf area 0.0.0.3
ip ospf area 0.0.0.3 type nssa
vrf RED ip load ospf
vrf RED ip ospf area 0.0.0.4
vrf RED ip ospf area 0.0.0.4 type stub
vrf RED no ip ospf area 0.0.0.4 default-metric 0
"""
        found = self.run_module(state="gathered")["gathered"]
        shown = [area.get("default_metric") for area in found["areas"]]
        self.assertEqual(shown, [None, False, None, False])
        self.assertIs(found["vrfs"][0]["areas"][0]["default_metric"], False)
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=found, commands=[])
        areas = [
            dict(area_id="0.0.0.1", default_metric=True),
            dict(area_id="0.0.0.2", default_metric=False),
            dict(area_id="0.0.0.3", type="normal"),
        ]
        self.run_module(
            changed=True,
            config=dict(areas=areas),
            commands=[
                "ip ospf area 0.0.0.1 default-metric 0",
                "no ip ospf area 0.0.0.2 default-metric 0",
                "ip ospf area 0.0.0.3 type normal",
            ],
        )
        bad = dict(areas=[dict(area_id="0.0.0.0", default_metric=False)])
        self.run_module(failed=True, config=bad)

    def test_router_id(self):
        self._data += """
ip router router-id 10.0.0.1
vrf RED ip load ospf
vrf RED ip router router-id 10.0.0.2
vrf BLUE ip router router-id 10.0.0.3
"""
        found = self.run_module(state="gathered")["gathered"]
        self.assertEqual(found["router_id"], "10.0.0.1")
        self.assertEqual([vrf["router_id"] for vrf in found["vrfs"]], ["10.0.0.2"])
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=found, commands=[])
        config = dict(router_id="10.0.0.9", vrfs=[dict(vrf="RED", router_id="10.0.0.2")])
        commands = ["ip router router-id 10.0.0.9"]
        self.run_module(changed=True, config=config, commands=commands)
        self.connection.edit_config.reset_mock()
        config = dict(vrfs=[dict(vrf="RED")])
        self.run_module(state="replaced", config=config, commands=[])
        for bad in ("0.0.0.0", "10.0.0", "10.0.0.256", "10.0.0.1.", "a"):
            self.run_module(failed=True, config=dict(router_id=bad))

    def test_deleted_entry_of_a_vrf(self):
        self.with_redistribution()
        self._data += "vrf RED ip ospf area 0.0.0.0\n"
        entry = dict(protocol="import", route_map="R1")
        self.run_module(
            changed=True,
            state="deleted",
            config=dict(vrfs=[dict(vrf="RED", redistribute=[entry])]),
            commands=['vrf RED no ip redist import into ospf route-map "R1"'],
        )
        self.connection.edit_config.reset_mock()
        self.run_module(
            changed=True,
            state="deleted",
            config=dict(vrfs=[dict(vrf="RED")]),
            commands=[
                'vrf RED no ip redist import into ospf route-map "R1"',
                "vrf RED no ip ospf area 0.0.0.0",
            ],
            sort=True,
        )

    def test_default_vrf_stays_when_the_task_names_another_one(self):
        self._data += "ip ospf bfd-state enable\n"
        self.with_redistribution()
        entry = dict(vrf="RED", admin_state="enable", areas=[dict(area_id="0.0.0.0")])
        for state in ("replaced", "overridden"):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True,
                state=state,
                config=dict(vrfs=[entry]),
                commands=["vrf RED ip ospf area 0.0.0.0", "vrf RED ip ospf admin-state enable"],
            )
        # an option of the default VRF, even an empty one, names it
        self.connection.edit_config.reset_mock()
        self.run_module(
            changed=True,
            state="overridden",
            config=dict(areas=[], vrfs=[dict(vrf="RED")]),
            commands=[
                "ip ospf admin-state disable",
                'no ip ospf interface "int_10"',
                "no ip ospf area 0.0.0.0",
            ],
        )
