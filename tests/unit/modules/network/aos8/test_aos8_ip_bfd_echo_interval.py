# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_bfd_echo_interval

from .aos8_module import TestAos8ResourceModule


class TestAos8IpBfdEchoIntervalModule(TestAos8ResourceModule):
    module = aos8_ip_bfd_echo_interval
    fixture = "aos8_ip_bfd_echo_interval.txt"

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], {"echo_interval": 200})

    def test_gathered_default(self):
        self._data = '! BFD:\nip bfd interface "t20" echo-interval 500\n'
        self.assertEqual(self.run_module(state="gathered")["gathered"], {"echo_interval": 300})
        self.run_module(config=dict(echo_interval=300), commands=[])

    def test_set(self):
        for state in ("merged", "replaced", "overridden"):
            self.connection.edit_config.reset_mock()
            self.run_module(state=state, config=dict(echo_interval=200), commands=[])
            self.run_module(
                changed=True,
                state=state,
                config=dict(echo_interval=300),
                commands=["ip bfd echo-interval 300"],
            )

    def test_deleted(self):
        self.run_module(changed=True, state="deleted", commands=["ip bfd echo-interval 300"])
        self._data = ""
        self.connection.edit_config.reset_mock()
        self.run_module(state="deleted", commands=[])

    def test_empty_snapshot(self):
        self._data = ""
        self.run_module(
            changed=True, config=dict(echo_interval=200), commands=["ip bfd echo-interval 200"]
        )
