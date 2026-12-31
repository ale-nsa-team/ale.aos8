# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_logging_global

from .aos8_module import TestAos8ResourceModule


class TestAos8LoggingGlobalModule(TestAos8ResourceModule):
    module = aos8_logging_global
    fixture = "aos8_logging_global.txt"

    @staticmethod
    def console(**options):
        return dict(console=options)

    def test_gathered(self):
        self.assertEqual(
            self.run_module(state="gathered")["gathered"], self.console(severity="warning")
        )

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.console(severity="warning"), commands=[])

    def test_enabled(self):
        self.run_module(config=self.console(state="enabled"), commands=[])
        config = self.console(state="enabled")
        commands = ["swlog console level info"]
        self.run_module(changed=True, state="replaced", config=config, commands=commands)

    def test_disabled(self):
        config = self.console(state="disabled")
        self.run_module(changed=True, config=config, commands=["swlog console level off"])
        self._data = "swlog console level off\n"
        self.connection.edit_config.reset_mock()
        self.run_module(config=config, commands=[])
        config = self.console(state="enabled")
        self.run_module(changed=True, config=config, commands=["swlog console level info"])

    def test_default_level(self):
        self._data = "! System Service:\nsystem timezone PST\n"
        self.assertEqual(self.run_module(state="gathered")["gathered"], {})
        self.run_module(state="deleted", commands=[])
        self.run_module(config=self.console(severity="info"), commands=[])

    def test_deleted(self):
        self.run_module(changed=True, state="deleted", commands=["swlog console level info"])

    def test_refused_values(self):
        self.run_module(failed=True, config=self.console(state="disabled", severity="info"))
        self.run_module(failed=True, config=dict(console={}))
