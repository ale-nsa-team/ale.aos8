# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_spb_global

from .aos8_module import TestAos8ResourceModule


class TestAos8SpbGlobalModule(TestAos8ResourceModule):
    module = aos8_spb_global
    fixture = "aos8_spb_global.txt"

    CONFIG = dict(
        admin_state="enable",
        control_bvlan=4001,
        bvlans=[
            dict(bvlan_id=4001, admin_state="enable", ect_id=1),
            dict(bvlan_id=4002, admin_state="enable", ect_id=2),
            dict(bvlan_id=4003, admin_state="enable", ect_id=16),
            dict(bvlan_id=4004, admin_state="disable", name="x y", ect_id=4),
        ],
        bridge_priority=100,
        source_id="0-2a-1d",
        control_address="alll2",
        timers=dict(spf=dict(second_wait=400, max_wait=2000)),
        graceful_restart=dict(helper=False),
        rapid_lsp_converge=dict(isid=5001),
        load_balance=True,
        overload=False,
        overload_on_boot=dict(enabled=True, timeout=60),
    )

    def stop(self):
        """SPB is disabled on the switch."""
        self._data = self._data.replace("spb isis admin-state enable\n", "")

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.CONFIG)

    def test_switch_without_spb(self):
        self._data = ""
        self.assertEqual(self.run_module(state="gathered")["gathered"], dict(admin_state="disable"))
        self.run_module(state="deleted", commands=[])

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.CONFIG, commands=[])

    def test_other_forms_of_the_same_value(self):
        self.run_module(config=dict(source_id="00-2A-1D", area_address="00.0.0"), commands=[])

    def test_refused_while_enabled(self):
        for change in (
            dict(load_balance=False),
            dict(control_bvlan=4002),
            dict(graceful_restart=dict(enabled=False)),
            dict(graceful_restart=dict(helper=True), admin_state="enable"),
        ):
            result = self.run_module(failed=True, config=change)
            self.assertIn("only while SPB is disabled", result["msg"])

    def test_the_task_disables_spb_first(self):
        config = dict(admin_state="disable", load_balance=False, control_bvlan=4002)
        commands = [
            "spb isis admin-state disable",
            "spb isis control-bvlan 4002",
            "no spb isis load-balance",
        ]
        self.run_module(changed=True, config=config, commands=commands)

    def test_changed_while_disabled(self):
        self.stop()
        config = dict(
            admin_state="enable", load_balance=False, graceful_restart=dict(enabled=False)
        )
        commands = [
            "no spb isis graceful-restart",
            "no spb isis load-balance",
            "spb isis admin-state enable",
        ]
        self.run_module(changed=True, config=config, commands=commands)

    def test_graceful_restart_changes_its_helper(self):
        self.stop()
        self._data += "no spb isis graceful-restart\n"
        config = dict(graceful_restart=dict(enabled=True, helper=False))
        commands = ["spb isis graceful-restart", "spb isis graceful-restart helper disable"]
        self.run_module(changed=True, config=config, commands=commands)

    def test_replaced_keeps_what_the_task_leaves_out(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=dict(bvlans=[dict(bvlan_id=4001), dict(bvlan_id=4004)]),
            commands=[
                "spb bvlan 4004 admin-state enable",
                'spb bvlan 4004 name "VLAN 4004"',
                "spb isis bridge-priority 32768",
                "spb isis source-id auto",
                "spb isis control-address alll1",
                "spb isis spf-wait",
                "spb isis rapid-lsp-converge admin-state disable",
                "spb isis rapid-lsp-converge isid 16776961",
                "no spb bvlan 4002",
                "no spb bvlan 4003",
                "no spb isis overload-on-boot",
            ],
        )

    def test_replaced_with_an_empty_list(self):
        result = self.run_module(failed=True, state="replaced", config=dict(bvlans=[]))
        self.assertIn("4001 is the control B-VLAN", result["msg"])

    def test_control_bvlan_moves_before_the_old_one_is_removed(self):
        self.stop()
        config = dict(self.CONFIG, control_bvlan=4002, bvlans=self.CONFIG["bvlans"][1:])
        commands = [
            "spb isis control-bvlan 4002",
            "no spb bvlan 4001",
            "spb isis admin-state enable",
        ]
        self.run_module(changed=True, state="overridden", config=config, commands=commands)

    def test_deleted(self):
        self.run_module(state="deleted", config=dict(bvlans=[dict(bvlan_id=4009)]), commands=[])
        self.run_module(
            changed=True,
            state="deleted",
            commands=[
                "spb isis admin-state disable",
                "spb isis bridge-priority 32768",
                "spb isis source-id auto",
                "spb isis control-address alll1",
                "spb isis spf-wait",
                "spb isis graceful-restart helper enable",
                "spb isis rapid-lsp-converge admin-state disable",
                "spb isis rapid-lsp-converge isid 16776961",
                "no spb bvlan 4001",
                "no spb bvlan 4002",
                "no spb bvlan 4003",
                "no spb bvlan 4004",
                "no spb isis load-balance",
                "no spb isis overload-on-boot",
            ],
        )

    def test_overload_state(self):
        limit = "Manual  (Overload Time Left : 59)"
        for text, value in (
            ("Manual  (Indefinitely in overload)", True),
            ("Manual on boot (Indefinitely in overload)", False),
            ("Manual on boot (Overload Time Left : 18)", False),
            (limit, None),
        ):
            data = self._data
            self._data = data.replace("= Disabled", "= " + text)
            gathered = self.run_module(state="gathered")["gathered"]
            self.assertEqual(gathered.get("overload"), value, text)
            self._data = data
        self._data = self._data.replace("= Disabled", "= " + limit)
        for wanted, command in ((True, "spb isis overload"), (False, "no spb isis overload")):
            self.connection.edit_config.reset_mock()
            self.run_module(changed=True, config=dict(overload=wanted), commands=[command])

    def test_a_model_without_spb(self):
        from ansible.module_utils.connection import ConnectionError

        def refuse(command):
            raise ConnectionError("ERROR: Invalid entry")

        self.connection.get.side_effect = refuse
        self._data = ""
        self.assertEqual(self.run_module(state="gathered")["gathered"], dict(admin_state="disable"))

    def test_refused_values(self):
        for bad in (
            dict(bridge_priority=65536),
            dict(area_address="49.0001"),
            dict(source_id="1-2"),
            dict(bvlans=[dict(bvlan_id=1)]),
            dict(bvlans=[dict(bvlan_id=4001, ect_id=17)]),
            dict(timers=dict(spf=dict(second_wait=2001))),
            dict(timers=dict(lsp=dict(max_wait=999))),
            dict(rapid_lsp_converge=dict(isid=255)),
            dict(overload_on_boot=dict(enabled=True, timeout=59)),
        ):
            self.run_module(failed=True, config=bad)
