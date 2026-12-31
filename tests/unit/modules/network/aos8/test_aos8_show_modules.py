# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from unittest.mock import MagicMock, patch

from ansible.module_utils.connection import ConnectionError

from ansible_collections.ale.aos8.plugins.filter.aos8_lldp_links import aos8_lldp_links
from ansible_collections.ale.aos8.plugins.modules import (
    aos8_config_backup,
    aos8_image_info,
    aos8_lldp_neighbors,
)
from ansible_collections.ale.aos8.tests.unit.modules.utils import set_module_args

from .aos8_module import TestAos8Module


SHOW = "ansible_collections.ale.aos8.plugins.module_utils.network.aos8.show.Connection"
MICROCODE = """   /flash/working
   Package           Release                 Size      Description         Secure Boot
-----------------+-------------------------+--------+---------------------+------------
Kaos.img          8.11.162.R01 relman@ba1a  -------- Alcatel-Lucent OS         No
"""
DIRECTORY = """CONFIGURATION STATUS
  Running CMM              : MASTER-PRIMARY,
  Running configuration    : WORKING,
  Certify/Restore Status   : CERTIFY NEEDED
SYNCHRONIZATION STATUS
  Running Configuration    : NOT SYNCHRONIZED
"""
SYSTEM = """System:
  Description:  Alcatel-Lucent Enterprise OS687024-SIM 8.11.162.R01 GA, August 19, 2026.,
"""
LOCAL = """  Chassis ID                   = 00:d0:1a:c1:ab:2b,
  System Name                  = leaf2,
  Management IP Address        = 1.1.1.1,
"""
PORTS = """Local Port 1/1/1 LLDP Info:
  Port ID                     = 1001 (Locally assigned),
Local Port 1/1/25A LLDP Info:
  Port ID                     = 1025 (Locally assigned),
"""
REMOTE = """Remote LLDP nearest-bridge Agents on Local Port 1/1/1:

    Chassis 00:d0:1a:c1:ab:ff, Port 1003:
      Remote ID                   = 1,
      System Name                 = (null),
Remote LLDP non-tpmr Agents on Local Port 1/1/1:

    Chassis 00:d0:1a:c1:ab:ff, Port 1003:
      Remote ID                   = 1,
      System Name                 = (null),

Remote LLDP nearest-bridge Agents on Local Port 1/1/25A:

    Chassis 00:d0:1a:c1:ab:2b, Port 1025:
      System Name                 = leaf2,

    Chassis 00:11:22:33:44:55, Port Ethernet 1:
      System Name                 = server 1,
"""


class ShowModule(TestAos8Module):
    outputs = {}

    def answer(self, command):
        if command not in self.outputs:
            raise ConnectionError("ERROR: refused")
        return self.outputs[command]

    def setUp(self):
        super(ShowModule, self).setUp()
        connection = MagicMock()
        connection.get.side_effect = self.answer
        self._patches = [patch(SHOW, return_value=connection)]
        if hasattr(self.module, "Connection"):
            self._patches.append(patch.object(self.module, "Connection", return_value=connection))
        for item in self._patches:
            item.start()

    def tearDown(self):
        for item in self._patches:
            item.stop()
        super(ShowModule, self).tearDown()

    def run_module(self, failed=False, **args):
        set_module_args(args)
        result = self.execute_module(failed=failed)
        return result if failed else result.get("gathered", result.get("parsed"))


class TestAos8LldpNeighborsModule(ShowModule):
    module = aos8_lldp_neighbors
    outputs = {
        "show lldp local-system": LOCAL,
        "show lldp local-port": PORTS,
        "show lldp remote-system": REMOTE,
    }

    def test_gathered(self):
        result = self.run_module()
        self.assertEqual(result["local_chassis_id"], "00:d0:1a:c1:ab:2b")
        self.assertEqual(result["local_system_name"], "leaf2")
        self.assertEqual(result["local_mgmt_ip"], "1.1.1.1")
        self.assertEqual(result["local_port_map"], {"1001": "1/1/1", "1025": "1/1/25A"})
        keys = ("local_port", "remote_chassis_id", "remote_port_id", "remote_system_name")
        self.assertEqual(
            [tuple(item[key] for key in keys) for item in result["neighbors"]],
            [
                ("1/1/1", "00:d0:1a:c1:ab:ff", "1003", None),
                ("1/1/25A", "00:d0:1a:c1:ab:2b", "1025", "leaf2"),
                ("1/1/25A", "00:11:22:33:44:55", "Ethernet 1", "server 1"),
            ],
        )
        # the switch that sees itself is not a link
        self.assertEqual(
            [link["device_b_port"] for link in aos8_lldp_links(result)], ["1003", "Ethernet 1"]
        )

    def test_no_neighbor(self):
        result = self.run_module(
            state="parsed", running_config="\n---SPLIT---\n".join([LOCAL, PORTS, ""])
        )
        self.assertEqual(result["neighbors"], [])
        self.assertEqual(aos8_lldp_links(result), [])
        self.assertEqual(aos8_lldp_links(None), [])

    def test_incomplete_text(self):
        result = self.run_module(failed=True, state="parsed", running_config=LOCAL)
        self.assertIn("show lldp remote-system", result["msg"])


class TestAos8ConfigBackupModule(ShowModule):
    module = aos8_config_backup
    outputs = {
        "show microcode": MICROCODE,
        "show microcode working": MICROCODE,
        "show microcode certified": MICROCODE.replace("8.11.162", "8.10.302"),
        "show running-directory": DIRECTORY,
        "show system": SYSTEM,
    }

    def test_gathered(self):
        self.assertEqual(
            self.run_module(),
            dict(
                aos_version="8.11.162.R01",
                working_version="8.11.162.R01",
                certified_version="8.10.302.R01",
                platform="OS687024-SIM",
                running_directory="working",
                certify_status="not_certified",
                synchronize_status="NOT SYNCHRONIZED",
                snapshot_path="/flash/netbox_backup.snap",
            ),
        )

    def test_two_cmms_and_four_texts(self):
        directory = DIRECTORY.replace("CERTIFY NEEDED", "CERTIFIED").replace(
            "STATUS\n  Running Configuration    : NOT",
            "STATUS\n  Flash Between CMMs       : SYNCHRONIZED,\n  Running Configuration    : NOT",
        )
        texts = [MICROCODE, MICROCODE, MICROCODE, directory]
        result = self.run_module(state="parsed", running_config="\n---SPLIT---\n".join(texts))
        self.assertEqual(result["certify_status"], "certified")
        self.assertEqual(result["synchronize_status"], "SYNCHRONIZED")
        self.assertEqual(result["platform"], "")


class TestAos8ImageInfoModule(ShowModule):
    module = aos8_image_info
    LISTING = "-rw-r--r--    1 root     root      80683008 Jan  1 12:00 %s\n"
    outputs = {
        "show microcode working": MICROCODE,
        "ls -l /flash/working": LISTING % "Kaos.img" + LISTING % "boot.cfg",
        "ls -l /flash/empty": "ls: /flash/empty: No such file or directory\n",
        "ls -l /flash/other": LISTING % "Uos.img",
        "show microcode certified": MICROCODE,
    }

    def test_working(self):
        image = dict(filename="Kaos.img", release="8.11.162.R01", size_bytes=80683008)
        image["full_path"] = "/flash/working/Kaos.img"
        self.assertEqual(self.run_module(), dict(directory="/flash/working", images=[image]))

    def test_other_directories(self):
        result = self.run_module(directory="/flash/other/")
        self.assertEqual(result["images"][0]["full_path"], "/flash/other/Uos.img")
        self.assertEqual(result["images"][0]["release"], "")
        # the size is unknown when the files cannot be listed
        self.assertIsNone(self.run_module(directory="/flash/certified")["images"][0]["size_bytes"])

    def test_refused_directories(self):
        for bad in (
            "/flash/nothere",
            "/flash/empty",
            "/etc",
            "/flash/working; reload",
            "/flash/../etc",
        ):
            self.run_module(failed=True, directory=bad)
