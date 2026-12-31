# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_igmp_snooping module
"""


class IgmpSnoopingArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_igmp_snooping module"""

    argument_spec = {
        "config": {
            "type": "dict",
            "options": {
                "snooping": {"type": "bool"},
                "vlans": {
                    "type": "list",
                    "elements": "dict",
                    "options": {
                        "vlan_id": {"type": "int", "required": True},
                        "snooping": {"type": "bool"},
                        "version": {"type": "int", "choices": [1, 2, 3]},
                        "querier": {"type": "bool"},
                        "fast_leave": {"type": "bool"},
                        "proxy": {"type": "bool"},
                        "query_interval": {"type": "int"},
                        "query_max_response_time": {"type": "int"},
                        "last_member_query_interval": {"type": "int"},
                        "robustness_variable": {"type": "int"},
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
