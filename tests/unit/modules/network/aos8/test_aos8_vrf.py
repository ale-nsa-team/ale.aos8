# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_vrf

from .aos8_module import TestAos8ResourceModule


class TestAos8VrfModule(TestAos8ResourceModule):
    module = aos8_vrf
    fixture = "aos8_vrf.txt"

    @staticmethod
    def entry(name, profile="max", no_autoload_vrrp=False):
        return {
            "vrf_name": name,
            "create": True,
            "profile": profile,
            "no_autoload_vrrp": no_autoload_vrrp,
            "default": False,
        }

    def test_gathered(self):
        result = self.run_module(state="gathered")
        self.assertEqual(
            result["gathered"],
            [self.entry("RED"), self.entry("BLUE", "low"), self.entry("GREEN", "max", True)],
        )

    def test_parsed(self):
        result = self.run_module(state="parsed", running_config=self._data)
        self.assertEqual([v["vrf_name"] for v in result["parsed"]], ["RED", "BLUE", "GREEN"])

    def test_parsed_ignores_lines_of_a_vrf(self):
        result = self.run_module(
            state="parsed", running_config="vrf default\nvrf RED ipv6 dos trap disable\n"
        )
        self.assertEqual(result["parsed"], [])

    def test_merged_new(self):
        self.run_module(
            changed=True,
            config=[dict(vrf_name="PINK")],
            commands=["vrf create PINK profile max", "vrf default"],
        )

    def test_merged_low_never_sends_the_vrrp_option(self):
        self.run_module(
            changed=True,
            config=[dict(vrf_name="PINK", profile="low", no_autoload_vrrp=True)],
            commands=["vrf create PINK profile low", "vrf default"],
        )

    def test_merged_idempotent(self):
        self.run_module(
            config=[
                dict(vrf_name="RED"),
                dict(vrf_name="BLUE"),
                dict(vrf_name="BLUE", profile="low", no_autoload_vrrp=True),
                dict(vrf_name="GREEN", profile="max", no_autoload_vrrp=True),
            ],
            commands=[],
        )

    def test_existing_and_new_in_either_order(self):
        for names in (["RED", "PINK"], ["PINK", "RED"]):
            self.connection.edit_config.reset_mock()
            self.run_module(
                changed=True,
                config=[dict(vrf_name=name) for name in names],
                commands=["vrf create PINK profile max", "vrf default"],
            )

    def test_profile_change_is_refused(self):
        for state in ("merged", "replaced", "overridden"):
            result = self.run_module(
                failed=True, state=state, config=[dict(vrf_name="BLUE", profile="max")]
            )
            self.assertIn("AOS cannot change", result["msg"])

    def test_vrrp_change_is_refused(self):
        result = self.run_module(failed=True, config=[dict(vrf_name="RED", no_autoload_vrrp=True)])
        self.assertIn("no_autoload_vrrp", result["msg"])

    def test_create_false(self):
        self.run_module(config=[dict(vrf_name="RED", create=False)], commands=[])
        result = self.run_module(failed=True, config=[dict(vrf_name="PINK", create=False)])
        self.assertIn("does not exist", result["msg"])

    def test_default_vrf_is_left_alone(self):
        for state in ("merged", "replaced", "deleted"):
            self.run_module(state=state, config=[dict(vrf_name="default")], commands=[])

    def test_name_with_a_space_is_refused(self):
        self.run_module(failed=True, config=[dict(vrf_name="A B")])

    def test_overridden(self):
        self.run_module(
            changed=True,
            state="overridden",
            config=[dict(vrf_name="BLUE", profile="low"), dict(vrf_name="PINK")],
            commands=["no vrf GREEN", "no vrf RED", "vrf create PINK profile max", "vrf default"],
            sort=True,
        )

    def test_deleted(self):
        self.run_module(
            changed=True, state="deleted", config=[dict(vrf_name="RED")], commands=["no vrf RED"]
        )

    def test_deleted_absent_is_idempotent(self):
        self.run_module(state="deleted", config=[dict(vrf_name="PINK")], commands=[])

    def test_deleted_all(self):
        self.run_module(
            changed=True,
            state="deleted",
            commands=["no vrf BLUE", "no vrf GREEN", "no vrf RED"],
            sort=True,
        )

    def test_rendered(self):
        result = self.run_module(state="rendered", config=[dict(vrf_name="RED", profile="low")])
        self.assertEqual(result["rendered"], ["vrf create RED profile low", "vrf default"])

    def test_check_mode_does_not_configure(self):
        result = self.run_module_check(config=[dict(vrf_name="PINK")])
        self.assertEqual(result["commands"], ["vrf create PINK profile max", "vrf default"])
