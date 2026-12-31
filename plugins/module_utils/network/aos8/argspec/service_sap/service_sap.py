# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_service_sap module
"""


class ServiceSapArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_service_sap module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "vrf": {"type": "str"},
                "service_id": {"type": "int", "required": True},
                "port": {"type": "str"},
                "linkagg": {
                    "type": "dict",
                    "options": {
                        "agg_id": {"type": "int", "required": True},
                        "agg_id2": {"type": "int"},
                    },
                },
                "sap_id": {"type": "str"},
                "description": {"type": "str"},
                "tcp_mss": {
                    "type": "dict",
                    "options": {
                        "overlay_profile": {"type": "str", "choices": ["spb", "ethernet"]},
                        "num": {"type": "int"},
                    },
                },
                "trusted": {"type": "str", "choices": ["trusted", "un-trusted"]},
                "priority": {"type": "int"},
                "stats": {"type": "str", "choices": ["enable", "disable"]},
                "admin_state": {"type": "str", "choices": ["enable", "disable"]},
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
