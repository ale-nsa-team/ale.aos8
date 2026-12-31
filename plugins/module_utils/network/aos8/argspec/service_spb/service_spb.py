# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_service_spb module
"""


class ServiceSpbArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_service_spb module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "service_id": {"type": "int", "required": True},
                "isid": {"type": "int"},
                "bvlan": {"type": "int"},
                "service_type": {"type": "str", "choices": ["e-lan", "e-line", "e-tree"]},
                "description": {"type": "str"},
                "multicast_mode": {"type": "str", "choices": ["head-end", "tandem"]},
                "vlan_xlation": {"type": "str", "choices": ["enable", "disable"]},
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
