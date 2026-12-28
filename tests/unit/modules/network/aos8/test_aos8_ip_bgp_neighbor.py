# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_ip_bgp_neighbor

from .aos8_module import TestAos8ResourceModule


class TestAos8IpBgpNeighborModule(TestAos8ResourceModule):
    module = aos8_ip_bgp_neighbor
    fixture = "aos8_ip_bgp_neighbor.txt"

    ENTRIES = [dict(ip_address=address) for address in ("1.1.1.20", "1.1.1.30", "1.1.1.40")]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_new_after_existing(self):
        config = [self.ENTRIES[0], dict(ip_address="3.3.3.3")]
        self.run_module(changed=True, config=config, commands=["ip bgp neighbor 3.3.3.3"])

    def test_overridden(self):
        self.run_module(
            changed=True,
            state="overridden",
            config=self.ENTRIES[:1],
            commands=["no ip bgp neighbor 1.1.1.30", "no ip bgp neighbor 1.1.1.40"],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(ip_address="3.3.3.3")], commands=[])
        self.assertEqual(len(self.run_module(changed=True, state="deleted")["commands"]), 3)
