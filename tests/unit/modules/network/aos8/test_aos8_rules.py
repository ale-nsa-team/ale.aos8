# -*- coding: utf-8 -*-

# Copyright (c) Ansible Project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
"""Rules that every resource module follows, checked with the snapshot of its own test."""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import importlib
import os
import re

import pytest
from ansible_collections.ale.aos8.tests.unit.modules.network.aos8.aos8_module import (
    TestAos8ResourceModule,
)
from ansible_collections.ale.aos8.tests.unit.modules.utils import AnsibleExitJson, set_module_args

HERE = os.path.dirname(__file__)
MODULES = os.path.join(HERE, "..", "..", "..", "..", "..", "plugins", "modules")
# what comes before the sections in the snapshot of a switch with VRFs
HEADER = "vrf create ZZ1 profile max\nvrf create ZZ2 profile low\nvrf default\n\n"


def resource_modules():
    for name in sorted(os.listdir(MODULES)):
        fixture = os.path.join(HERE, "fixtures", name[:-3] + ".txt")
        if name.startswith("aos8_") and os.path.exists(fixture):
            with open(os.path.join(MODULES, name)) as stream:
                if "running_config:" in stream.read():
                    yield name[:-3]


class Run(TestAos8ResourceModule):
    """Runs a module with the data of its fixture."""

    __test__ = False

    def runTest(self):
        pass


@pytest.fixture(params=list(resource_modules()))
def switch(request):
    path = "ansible_collections.ale.aos8.plugins.modules." + request.param
    run = Run("runTest")
    run.module = importlib.import_module(path)
    run.fixture = request.param + ".txt"
    run.setUp()
    run.name = request.param
    yield run
    run.doCleanups()
    run.tearDown()


def without_none(value):
    if isinstance(value, dict):
        return dict((k, without_none(v)) for k, v in value.items() if v is not None)
    return [without_none(v) for v in value] if isinstance(value, list) else value


def entries(gathered):
    """Each entry of a list alone, as a task can give it."""
    if isinstance(gathered, list):
        return [[entry] for entry in gathered]
    return [dict(vrfs=[entry]) for entry in gathered.get("vrfs") or []]


def vrf_name(config):
    entry = config[0] if isinstance(config, list) else config["vrfs"][0]
    if "address_families" in entry and "name" in entry:
        return None if entry["name"] == "default" else entry["name"]
    for key in ("vrf", "vrf_name", "dest_vrf_name"):
        if entry.get(key):
            return None if entry[key] == "default" else entry[key]
    return None


def test_gathered_data_given_back_changes_nothing(switch):
    config = without_none(switch.run_module(state="gathered")["gathered"])
    for state in ("merged", "replaced", "overridden"):
        switch.run_module(state=state, config=config, commands=[])


def test_one_entry_given_back_changes_nothing(switch):
    config = without_none(switch.run_module(state="gathered")["gathered"])
    for entry in entries(config):
        switch.run_module(state="merged", config=entry, commands=[])


def test_whole_snapshot_is_read_like_the_section(switch):
    if switch.name == "aos8_vrf":
        pytest.skip("its data is the header")
    expected = switch.run_module(state="gathered")["gathered"]
    parsed = switch.run_module(state="parsed", running_config=HEADER + switch._data)["parsed"]
    assert parsed == expected


def test_deleted_stays_in_the_vrf_of_the_task(switch):
    if switch.name == "aos8_vrf":
        pytest.skip("it manages the VRFs")
    config = without_none(switch.run_module(state="gathered")["gathered"])
    for entry in entries(config):
        set_module_args(dict(state="deleted", config=entry))
        with pytest.raises(AnsibleExitJson) as done:
            switch.module.main()
        for command in done.value.args[0]["commands"]:
            found = re.match(r"(?:no )?vrf (\S+) ", command)
            assert (found.group(1) if found else None) == vrf_name(entry), command
