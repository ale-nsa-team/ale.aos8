# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from unittest.mock import patch

from ansible_collections.ale.aos8.plugins.modules import aos8_service_sap

from .aos8_module import TestAos8ResourceModule


class TestAos8ServiceSapModule(TestAos8ResourceModule):
    module = aos8_service_sap
    fixture = "aos8_service_sap.txt"

    ENTRIES = [
        dict(service_id=170, port="1/1/21", sap_id="20", stats="enable", admin_state="enable"),
        dict(service_id=100, vrf="RED", port="1/1/21", sap_id="0", admin_state="enable"),
        dict(
            service_id=100,
            vrf="RED",
            port="1/1/21",
            sap_id="10",
            trusted="un-trusted",
            priority=6,
            description="un-trusted 3",
            admin_state="disable",
        ),
        dict(service_id=100, vrf="RED", port="1/1/21", sap_id="30-32", admin_state="enable"),
        dict(
            service_id=100,
            vrf="RED",
            linkagg=dict(agg_id=10),
            sap_id="20",
            description="x",
            admin_state="enable",
        ),
    ]

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.ENTRIES)

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.ENTRIES, commands=[])

    def test_vrf_comes_from_the_service(self):
        entry = dict(service_id=100, port="1/1/21")
        self.run_module(
            config=[dict(entry, sap_id=":0", trusted="trusted", stats="disable")], commands=[]
        )
        commands = ["vrf RED service 100 sap port 1/1/21:all"]
        self.run_module(changed=True, config=[dict(entry, sap_id="all")], commands=commands)

    def test_warning_without_an_ethernet_segment(self):
        entry = dict(service_id=100, port="1/1/21")
        text = "These access ports of EVPN services are not Ethernet segments: port 1/1/21, linkagg 13."
        self._data = "service access linkagg 13 \n" + self._data
        group = dict(service_id=100, linkagg=dict(agg_id=13))
        for state in ("merged", "replaced", "overridden"):
            with patch("ansible.module_utils.basic.AnsibleModule.warn") as warn:
                self.run_module(
                    changed=True,
                    state=state,
                    config=[entry, dict(entry, sap_id="0", stats="enable"), group],
                )
            self.connection.edit_config.reset_mock()
            self.assertEqual(warn.call_count, 1)
            self.assertTrue(warn.call_args[0][0].startswith(text))

    def test_no_warning(self):
        for changed, state, entry in (
            # an Ethernet segment, a service without EVPN, a port that is not an access port yet
            (False, "merged", dict(service_id=100, linkagg=dict(agg_id=10), sap_id="20")),
            (False, "merged", dict(service_id=170, port="1/1/21", sap_id="20", stats="enable")),
            (True, "merged", dict(service_id=100, port="1/1/9")),
            (True, "deleted", dict(service_id=100, port="1/1/21")),
            (False, "rendered", dict(service_id=100, port="1/1/21")),
        ):
            with patch("ansible.module_utils.basic.AnsibleModule.warn") as warn:
                self.run_module(changed=changed, state=state, config=[entry])
            warn.assert_not_called()
            self.connection.edit_config.reset_mock()

    def test_replaced(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=[dict(service_id=100, port="1/1/21", sap_id="10", tcp_mss=dict(num=1300))],
            commands=[
                "vrf RED no service 100 sap port 1/1/21:10 description",
                "vrf RED service 100 sap port 1/1/21:10 tcp-mss 1300 trusted admin-state enable",
            ],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=[dict(service_id=100, port="1/1/9")], commands=[])
        commands = ["vrf RED no service 100 sap port 1/1/21:0"]
        config = [dict(service_id=100, port="1/1/21")]
        self.run_module(changed=True, state="deleted", config=config, commands=commands)

    def test_refused_values(self):
        for bad in (
            dict(service_id=100),
            dict(service_id=100, port="1/1/1", linkagg=dict(agg_id=1)),
            dict(service_id=999, port="1/1/1"),
            dict(service_id=100, port="1/1/1", vrf="default"),
            dict(service_id=100, port="1/1/1", vrf="BLUE"),
        ):
            self.run_module(
                failed=bad.get("vrf") != "default",
                changed=bad.get("vrf") == "default",
                config=[bad],
            )
