# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_lag_interfaces module
"""


class LagInterfacesArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_lag_interfaces module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "agg_id": {"type": "int", "required": True},
                "type": {"type": "str", "choices": ["static", "lacp"]},
                "size": {"type": "int"},
                "name": {"type": "str"},
                "hash": {
                    "type": "str",
                    "choices": [
                        "source-mac",
                        "destination-mac",
                        "source-and-destination-mac",
                        "source-ip",
                        "destination-ip",
                        "source-and-destination-ip",
                        "tunnel-protocol",
                    ],
                },
                "admin_state": {"type": "str", "choices": ["enable", "disable"]},
                "actor_admin_key": {"type": "int", "no_log": False},
                "actor_system_id": {"type": "str"},
                "actor_system_priority": {"type": "int"},
                "partner_system_id": {"type": "str"},
                "partner_system_priority": {"type": "int"},
                "partner_admin_key": {"type": "int", "no_log": False},
                "members": {
                    "type": "list",
                    "elements": "dict",
                    "options": {"member": {"type": "str", "required": True}},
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
