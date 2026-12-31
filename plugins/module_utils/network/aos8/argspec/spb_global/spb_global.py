# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_spb_global module
"""


class SpbGlobalArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_spb_global module"""

    argument_spec = {
        "config": {
            "type": "dict",
            "options": {
                "admin_state": {"type": "str", "choices": ["enable", "disable"]},
                "control_bvlan": {"type": "int"},
                "bvlans": {
                    "type": "list",
                    "elements": "dict",
                    "options": {
                        "bvlan_id": {"type": "int", "required": True},
                        "name": {"type": "str"},
                        "admin_state": {"type": "str", "choices": ["enable", "disable"]},
                        "ect_id": {"type": "int"},
                    },
                },
                "bridge_priority": {"type": "int"},
                "area_address": {"type": "str"},
                "source_id": {"type": "str"},
                "control_address": {"type": "str", "choices": ["alll1", "alll2", "allis"]},
                "timers": {
                    "type": "dict",
                    "options": {
                        "spf": {
                            "type": "dict",
                            "options": {
                                "initial_wait": {"type": "int"},
                                "second_wait": {"type": "int"},
                                "max_wait": {"type": "int"},
                            },
                        },
                        "lsp": {
                            "type": "dict",
                            "options": {
                                "initial_wait": {"type": "int"},
                                "second_wait": {"type": "int"},
                                "max_wait": {"type": "int"},
                            },
                        },
                    },
                },
                "graceful_restart": {
                    "type": "dict",
                    "options": {"enabled": {"type": "bool"}, "helper": {"type": "bool"}},
                },
                "rapid_lsp_converge": {
                    "type": "dict",
                    "options": {"enabled": {"type": "bool"}, "isid": {"type": "int"}},
                },
                "load_balance": {"type": "bool"},
                "overload": {"type": "bool"},
                "overload_on_boot": {
                    "type": "dict",
                    "options": {
                        "enabled": {"type": "bool", "required": True},
                        "timeout": {"type": "int"},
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
