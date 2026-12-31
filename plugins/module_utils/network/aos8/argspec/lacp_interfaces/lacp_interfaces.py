# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_lacp_interfaces module
"""


class LacpInterfacesArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_lacp_interfaces module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "name": {"type": "str", "required": True},
                "port_priority": {"type": "int"},
                "mode": {"type": "str", "choices": ["active", "passive"]},
                "rate": {"type": "str", "choices": ["fast", "normal"]},
                "system": {
                    "type": "dict",
                    "options": {"priority": {"type": "int"}, "address": {"type": "str"}},
                },
                "partner": {
                    "type": "dict",
                    "options": {
                        "system_address": {"type": "str"},
                        "system_priority": {"type": "int"},
                        "key": {"type": "int", "no_log": False},
                        "port": {"type": "int"},
                        "port_priority": {"type": "int"},
                    },
                },
            },
        },
        "running_config": {"type": "str"},
        "state": {
            "type": "str",
            "choices": [
                "merged",
                "replaced",
                "overridden",
                "deleted",
                "gathered",
                "rendered",
                "parsed",
            ],
            "default": "merged",
        },
    }
