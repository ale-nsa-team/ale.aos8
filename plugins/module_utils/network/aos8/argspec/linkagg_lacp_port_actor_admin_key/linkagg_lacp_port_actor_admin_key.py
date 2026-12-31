# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_linkagg_lacp_port_actor_admin_key module
"""


class LinkaggLacpPortActorAdminKeyArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_linkagg_lacp_port_actor_admin_key module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "port": {"type": "str", "required": True},
                "port_range_end": {"type": "str"},
                "actor_admin_key": {"type": "int", "no_log": False},
                "actor_admin_state": {
                    "type": "list",
                    "elements": "str",
                    "choices": [
                        "active",
                        "timeout",
                        "aggregate",
                        "synchronize",
                        "collect",
                        "distribute",
                        "default",
                        "expire",
                        "none",
                    ],
                },
                "actor_system_id": {"type": "str"},
                "actor_system_priority": {"type": "int"},
                "partner_admin_system_id": {"type": "str"},
                "partner_admin_key": {"type": "int", "no_log": False},
                "partner_admin_system_priority": {"type": "int"},
                "partner_admin_state": {
                    "type": "list",
                    "elements": "str",
                    "choices": [
                        "active",
                        "timeout",
                        "aggregate",
                        "synchronize",
                        "collect",
                        "distribute",
                        "default",
                        "expire",
                        "none",
                    ],
                },
                "actor_port_priority": {"type": "int"},
                "partner_admin_port": {"type": "int"},
                "partner_admin_port_priority": {"type": "int"},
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
