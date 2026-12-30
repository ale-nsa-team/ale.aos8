# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_spb_interfaces module
"""


class SpbInterfacesArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_spb_interfaces module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "port": {"type": "str"},
                "agg_id": {"type": "int"},
                "admin_state": {"type": "str", "choices": ["enable", "disable"]},
                "type": {"type": "str", "choices": ["p2p", "multi-access"]},
                "metric": {"type": "int"},
                "hello_interval": {"type": "int"},
                "hello_multiplier": {"type": "int"},
                "priority": {"type": "int"},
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
