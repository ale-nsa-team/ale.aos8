# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_prefix_lists module
"""


class PrefixListsArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_prefix_lists module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "vrf": {"type": "str"},
                "afi": {"type": "str", "required": True, "choices": ["ipv4", "ipv6"]},
                "prefix_lists": {
                    "type": "list",
                    "elements": "dict",
                    "options": {
                        "name": {"type": "str", "required": True},
                        "entries": {
                            "type": "list",
                            "elements": "dict",
                            "options": {
                                "prefix": {"type": "str", "required": True},
                                "action": {"type": "str", "choices": ["permit", "deny"]},
                                "le": {"type": "int"},
                                "aggregate": {"type": "bool"},
                            },
                        },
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
