# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from unittest.mock import patch

from ansible.module_utils.connection import ConnectionError
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    asplain,
    dotted_area,
    netmask,
    refusal,
)
from ansible_collections.ale.aos8.plugins.modules import aos8_vlans

from .aos8_module import TestAos8ResourceModule


ANSWER = b"vlan 5000 admin-state enable\r\nERROR: Invalid VLAN id\r\n\r\nsw1-> "


class TestAos8Base(TestAos8ResourceModule):
    module = aos8_vlans
    fixture = "aos8_vlans.txt"

    def test_refused_command(self):
        for answer in (str(ANSWER), ANSWER.decode()):
            self.connection.edit_config.side_effect = ConnectionError(answer)
            result = self.run_module(failed=True, config=[dict(vlan_id=5000)])
            self.assertEqual(
                result["msg"],
                "The switch refused the command 'vlan 5000 admin-state enable': ERROR: Invalid VLAN id",
            )
            self.assertEqual(result["commands"], ["vlan 5000 admin-state enable"])

    def test_the_whole_command_is_named(self):
        sent = 'ip interface "users" address 10.0.0.1 mask 255.255.255.0 vlan 4090 rtr-port linkagg 7'
        answer = "%s\r\nERROR: Invalid ifindex 40000007.\r\n" % sent[:78]
        self.assertIn("'%s'" % sent, refusal(answer, ["vlan 1", sent]))
        self.assertIn("'hidden'", refusal(answer, ["vlan 1", sent], ["vlan 1", "hidden"]))

    def test_warnings_of_the_switch_are_shown(self):
        warning = "WARNING: Vlan 30 does not currently exist"
        self.connection.edit_config.return_value = {"response": ["", "%s\r\n\r\nsw1-> " % warning]}
        with patch("ansible.module_utils.basic.AnsibleModule.warn") as warn:
            self.run_module(
                changed=True,
                config=[dict(vlan_id=30)],
                commands=["vlan 30 admin-state enable"],
            )
        warn.assert_called_once_with("The switch answered: %s" % warning)

    def test_other_errors_are_kept(self):
        self.assertEqual(refusal("timed out"), "timed out")
        self.assertEqual(refusal("ERROR: no command"), "ERROR: no command")

    def test_netmask(self):
        self.assertEqual(netmask("24"), "255.255.255.0")
        self.assertEqual(netmask(0), "0.0.0.0")
        self.assertIsNone(netmask("33"))
        self.assertIsNone(netmask("x"))

    def test_dotted_area(self):
        self.assertEqual(dotted_area("0"), "0.0.0.0")
        self.assertEqual(dotted_area("257"), "0.0.1.1")
        self.assertEqual(dotted_area("0.0.0.5"), "0.0.0.5")

    def test_asplain(self):
        self.assertEqual(asplain("1.10"), "65546")
        self.assertEqual(asplain(65001), "65001")
