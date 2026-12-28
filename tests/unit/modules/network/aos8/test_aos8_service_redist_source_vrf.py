# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_service_redist_source_vrf

from .aos8_module import TestAos8ResourceModule


class TestAos8ServiceRedistSourceVrfModule(TestAos8ResourceModule):
    module = aos8_service_redist_source_vrf
    fixture = "aos8_service_redist_source_vrf.txt"

    ENTRIES = [
        dict(service_id=150, vrf_name="RED", source_vrf="EXT", all_routes=True),
        dict(service_id=150, vrf_name="RED", source_vrf="OTHER", route_map="R1"),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_change(self):
        for state in ("merged", "replaced"):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True,
                state=state,
                config=[dict(service_id=150, source_vrf="OTHER", all_routes=True)],
                commands=[
                    "vrf RED no service 150 redist source-vrf OTHER",
                    "vrf RED service 150 redist source-vrf OTHER all-routes",
                ],
            )

    def test_warning_when_the_default_vrf_stays(self):
        self._data = self._data.replace("source-vrf EXT", "source-vrf ")
        commands = ["vrf RED no service 150 redist source-vrf default"]
        config = [dict(service_id=150, source_vrf="default")]
        result = self.run_module(changed=True, state="deleted", config=config, commands=commands)
        self.assertEqual(result["after"][0]["source_vrf"], "default")

    def test_own_vrf(self):
        entry = dict(service_id=150, source_vrf="RED", all_routes=True)
        self.run_module(config=[entry], commands=[])
        self._data = self._data.replace("source-vrf OTHER", "source-vrf RED")
        commands = ["vrf RED no service 150 redist source-vrf RED"]
        self.run_module(changed=True, config=[entry], commands=commands)

    def test_refused_values(self):
        for bad in (
            dict(service_id=150, source_vrf="X"),
            dict(service_id=150, source_vrf="X", all_routes=True, route_map="R1"),
            dict(service_id=999, source_vrf="X", all_routes=True),
        ):
            self.run_module(failed=True, config=[bad])
