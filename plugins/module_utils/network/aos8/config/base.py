# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type


import ast
import re

from collections import OrderedDict

from ansible.module_utils.common.text.converters import to_text
from ansible.module_utils.connection import ConnectionError
from ansible_collections.ansible.netcommon.plugins.module_utils.network.common.cfg.base import (
    ConfigBase,
)
from ansible_collections.ansible.netcommon.plugins.module_utils.network.common.utils import (
    remove_empties,
)

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.facts import Facts


def quote(value):
    """Quote a free-text value the way AOS shows it in the configuration snapshot."""
    return '"%s"' % str(value).strip('"')


def netmask(prefix):
    """The subnet mask of a prefix length, None when the length is not valid."""
    if not str(prefix).isdigit() or int(prefix) > 32:
        return None
    bits = (0xFFFFFFFF << (32 - int(prefix))) & 0xFFFFFFFF
    return ".".join(str((bits >> shift) & 255) for shift in (24, 16, 8, 0))


def vrf_prefix(item):
    """The start of a command for the VRF of an item, empty for the default VRF."""
    name = item.get("vrf_name")
    return "vrf %s " % name if name and name != "default" and not item.get("default") else ""


def dotted_area(area):
    """The dotted form of an OSPF area, the only one AOS accepts: 1 -> 0.0.0.1"""
    if not str(area).isdigit():
        return area
    return ".".join(str((int(area) >> shift) & 255) for shift in (24, 16, 8, 0))


def asplain(number):
    """The decimal form of an autonomous system number, the one AOS shows: 1.10 -> 65546"""
    parts = str(number).split(".")
    if len(parts) == 2 and all(part.isdigit() for part in parts):
        return str(int(parts[0]) * 65536 + int(parts[1]))
    return str(number)


def answer_lines(text, *kinds):
    """The lines of an answer of the switch that start with ERROR: or WARNING:"""
    start = re.compile(r"(?:%s): " % "|".join(kinds), re.I)
    return [line.strip() for line in to_text(text).splitlines() if start.match(line.strip())]


def refusal(error, commands=(), shown=()):
    """A readable message from the answer of the switch to a refused command."""
    text = to_text(error)
    if re.match(r"b['\"]", text):
        try:
            text = to_text(ast.literal_eval(text))
        except (SyntaxError, ValueError):
            pass
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    answers = answer_lines(text, "ERROR", "WARNING")
    if not answers or lines[0] in answers:
        return text.strip()
    # the terminal cuts the echo of a long command, and a command can hold a secret
    pairs = zip(commands, shown or commands)
    command = next((text for sent, text in pairs if sent.startswith(lines[0])), lines[0])
    return "The switch refused the command '%s': %s" % (command, " ".join(answers))


class Aos8ResourceBase(ConfigBase):
    """Common engine for the aos8 resource modules.

    The configuration of a resource is handled as a flat list of items.
    A subclass describes one item: its key, how to create or change it and
    how to remove it. The engine compares the wanted items with the items found
    on the switch and builds the command list for each state.
    """

    RESOURCE = None
    gather_subset = ["!all", "!min"]
    # values applied to attributes left out when state is replaced or overridden
    REPLACE_DEFAULTS = {}
    # refuse a config whose options have no value
    NEEDS_VALUES = True
    # send the removals before the additions
    DELETE_FIRST = True

    def __init__(self, module):
        super(Aos8ResourceBase, self).__init__(module)
        self.gather_network_resources = [self.RESOURCE]

    # ---- hooks -----------------------------------------------------------------
    def flatten(self, config):
        """Turn the module ``config`` structure into a list of items."""
        return [remove_empties(item) for item in config or []]

    def normalize(self, item):
        return item

    def item_key(self, item):
        raise NotImplementedError

    def item_scope(self, item):
        """Items sharing a scope are replaced together when state is replaced."""
        return self.item_key(item)

    def comparable(self, item):
        return dict((k, v) for k, v in item.items() if v is not None)

    def is_protected(self, item):
        """Protected items are never removed by the overridden and deleted states."""
        return False

    def order(self, item):
        return 0

    def validate(self, item):
        pass

    def matches_delete(self, want, have):
        return self.item_key(want) == self.item_key(have)

    def set_commands(self, want, have):
        raise NotImplementedError

    def delete_commands(self, have):
        raise NotImplementedError

    def finalize(self, commands, want, have):
        return commands

    def display(self, commands):
        """The commands as returned to the user (secrets hidden)."""
        return commands

    # ---- engine ----------------------------------------------------------------
    def get_facts(self, data=None):
        facts, _warnings = Facts(self._module).get_facts(
            self.gather_subset,
            self.gather_network_resources,
            data=data,
        )
        return facts["ansible_network_resources"].get(self.RESOURCE)

    def _items(self, config):
        if isinstance(config, dict):
            config = remove_empties(config)
        return [self.normalize(item) for item in self.flatten(config)]

    def execute_module(self):
        result = {"changed": False}
        state = self.state
        config = self._module.params.get("config")

        if state == "gathered":
            result["gathered"] = self.get_facts()
            return result

        if state == "parsed":
            running_config = self._module.params.get("running_config")
            if not running_config:
                self._module.fail_json(
                    msg="value of running_config parameter must not be empty for state parsed",
                )
            result["parsed"] = self.get_facts(data=running_config)
            return result

        if state in ("merged", "replaced", "overridden", "rendered") and not config:
            self._module.fail_json(
                msg="value of config parameter must not be empty for state {0}".format(state),
            )

        want = self._items(config) if config else []
        if not want and state != "deleted" and self.NEEDS_VALUES:
            self._module.fail_json(msg="config is empty, state {0} needs values".format(state))

        if state == "rendered":
            result["rendered"] = self.display(self.build_commands("merged", want, []))
            return result

        before = self.get_facts()
        commands = self.build_commands(state, want, self._items(before))
        result["before"] = before
        result["commands"] = self.display(commands)
        if commands:
            result["changed"] = True
            if not self._module.check_mode:
                self._send(commands, result["commands"])
                result["after"] = self.get_facts()
        return result

    def _send(self, commands, shown):
        try:
            answer = self._connection.edit_config(commands)
        except ConnectionError as exc:
            self._module.fail_json(msg=refusal(exc, commands, shown), commands=shown)
        if isinstance(answer, dict):
            for text in answer.get("response") or []:
                for line in answer_lines(text, "WARNING"):
                    self._module.warn("The switch answered: %s" % line)

    def build_commands(self, state, want, have):
        have_map = OrderedDict((self.item_key(item), item) for item in have)
        want_map = OrderedDict((self.item_key(item), item) for item in want)
        to_set = []
        to_delete = []

        if state in ("merged", "replaced", "overridden"):
            for key, item in want_map.items():
                current = have_map.get(key)
                if state == "merged" and current:
                    item = dict(current, **item)
                elif state != "merged":
                    item = dict(self.REPLACE_DEFAULTS, **item)
                self.validate(item)
                if current is None or self.comparable(item) != self.comparable(current):
                    to_set.append((item, current))

            if state == "replaced":
                scopes = [self.item_scope(item) for item in want]
                to_delete = [
                    item
                    for key, item in have_map.items()
                    if key not in want_map and self.item_scope(item) in scopes
                ]
            elif state == "overridden":
                to_delete = [item for key, item in have_map.items() if key not in want_map]

        elif state == "deleted":
            if want:
                to_delete = [
                    item for item in have if any(self.matches_delete(w, item) for w in want)
                ]
            else:
                to_delete = list(have)

        to_delete = [item for item in to_delete if not self.is_protected(item)]

        removals = []
        for item in sorted(to_delete, key=self.order, reverse=True):
            removals.extend(self.delete_commands(item))
        additions = []
        for item, current in sorted(to_set, key=lambda pair: self.order(pair[0])):
            additions.extend(self.set_commands(item, current))
        commands = removals + additions if self.DELETE_FIRST else additions + removals
        return self.finalize(commands, want, have)


class Aos8VrfBase(Aos8ResourceBase):
    """Resources made of items that can be in any VRF."""

    def normalize(self, item):
        item = dict(item)
        if item.pop("default", False) or item.get("vrf_name") == "default":
            item.pop("vrf_name", None)
        return item


class Aos8AttributeBase(Aos8VrfBase):
    """One attribute of IP interfaces created by another module.

    AOS removes the attribute from its configuration when it is put back to DEFAULT.
    This is done when state is deleted, and when state is overridden for the
    interfaces left out.
    """

    NAME = "interface_name"
    ATTRIBUTE = None
    DEFAULT = None
    COMMAND = None

    def item_key(self, item):
        return (item.get("vrf_name"), item.get("ip_version", "ip"), item[self.NAME])

    def comparable(self, item):
        return item.get(self.ATTRIBUTE)

    def validate(self, item):
        if item.get(self.ATTRIBUTE) is None:
            self._module.fail_json(msg="%s needs %s" % (item[self.NAME], self.ATTRIBUTE))

    def set_commands(self, want, have):
        values = (vrf_prefix(want), want.get("ip_version", "ip"), self.COMMAND, quote(want[self.NAME]))
        return ["%s%s %s %s " % values + self.attribute(want)]

    def attribute(self, item):
        return "%s %s" % (self.ATTRIBUTE.replace("_", "-"), item[self.ATTRIBUTE])

    def delete_commands(self, have):
        if self.DEFAULT is None or have.get(self.ATTRIBUTE) == self.DEFAULT:
            return []
        return self.set_commands(dict(have, **{self.ATTRIBUTE: self.DEFAULT}), have)


class Aos8SettingBase(Aos8VrfBase):
    """Settings that always exist, for the switch or for the VRF of the task.

    The facts hold the VRF of the task only, so there is a single item. AOS removes a
    setting from its configuration when it is put back to its default value. This is
    done when state is deleted.
    """

    SETTINGS = ()
    COMMAND = None

    def flatten(self, config):
        if not config:
            return []
        names = [name for name, _keyword in self.SETTINGS]
        if self.state != "deleted" and all(config.get(name) is None for name in names):
            self._module.fail_json(msg="config needs %s" % " or ".join(names))
        return super(Aos8SettingBase, self).flatten([config])

    def item_key(self, item):
        return self.RESOURCE

    def comparable(self, item):
        return dict((name, item.get(name)) for name, _keyword in self.SETTINGS)

    def set_commands(self, want, have):
        return [
            "%s%s %s %s" % (vrf_prefix(want), self.COMMAND, keyword, want[name])
            for name, keyword in self.SETTINGS
            if want.get(name) is not None and want[name] != (have or {}).get(name)
        ]

    def delete_commands(self, have):
        return self.set_commands(dict(have, **self.REPLACE_DEFAULTS), have)
