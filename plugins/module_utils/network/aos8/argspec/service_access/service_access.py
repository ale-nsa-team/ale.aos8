# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_service_access module
"""


class ServiceAccessArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_service_access module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "port": {"type": "str"},
                "agg_id": {"type": "int"},
                "agg_id_range_end": {"type": "int"},
                "hybrid": {"type": "str", "choices": ["enable", "disable"]},
                "vlan_xlation": {"type": "str", "choices": ["enable", "disable"]},
                "description": {"type": "str"},
                "evpn_ethernet_segment": {"type": "str", "choices": ["enable", "disable"]},
                "esi": {"type": "str"},
                "multi_homing": {"type": "str", "choices": ["all-active", "single-active"]},
                "es_description": {"type": "str"},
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
