# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type


import re

from copy import deepcopy

from ansible_collections.ansible.netcommon.plugins.module_utils.network.common import utils


# start of a snapshot line, for the default VRF or another one
VRF = r'^\s*(?:vrf "?(?P<vrf_name>[^"\s]+)"? )?'


class Aos8FactsBase(object):
    """Base class for the aos8 resource facts.

    A subclass sets RESOURCE, ARGSPEC and COMMAND and implements parse(),
    which turns the device output into the ``config`` structure of the module.
    COMMAND is one command, or several ones when the resource is in several parts of
    the configuration. parse() then has all the outputs in one text.
    """

    RESOURCE = None
    ARGSPEC = None
    COMMAND = None

    def __init__(self, module, subspec="config", options="options"):
        self._module = module
        self.argument_spec = self.ARGSPEC.argument_spec

    def get_device_data(self, connection):
        commands = [self.COMMAND] if isinstance(self.COMMAND, str) else self.COMMAND
        return "\n".join(connection.get(command) or "" for command in commands)

    def parse(self, data):
        raise NotImplementedError

    def task_vrf(self):
        """The VRF given in the task, None for the default VRF."""
        config = self._module.params.get("config")
        config = config if isinstance(config, dict) else {}
        name = config.get("vrf_name")
        return None if config.get("default") or name == "default" else name

    @staticmethod
    def matches(pattern, data):
        """The named groups of each line that matches. The default VRF is left out."""
        found = []
        for line in data.splitlines():
            match = re.match(VRF + pattern, line)
            if match:
                entry = dict((key, value) for key, value in match.groupdict().items() if value)
                if entry.get("vrf_name") == "default":
                    del entry["vrf_name"]
                found.append(entry)
        return found

    def _empty(self):
        return [] if self.argument_spec["config"]["type"] == "list" else {}

    def populate_facts(self, connection, ansible_facts, data=None):
        if data is None:
            data = self.get_device_data(connection)

        objs = self.parse(data or "")
        facts = self._empty()
        if objs:
            params = utils.validate_config(self.argument_spec, {"config": deepcopy(objs)})
            if isinstance(params["config"], list):
                facts = [utils.remove_empties(cfg) for cfg in params["config"]]
            else:
                facts = utils.remove_empties(params["config"])

        ansible_facts["ansible_network_resources"].pop(self.RESOURCE, None)
        ansible_facts["ansible_network_resources"][self.RESOURCE] = facts
        return ansible_facts
