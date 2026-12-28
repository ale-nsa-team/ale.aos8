# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_ip_export module
"""


class IpExportArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_ip_export module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "vrf_name": {"type": "str"},
                "export_type": {
                    "type": "str",
                    "choices": [
                        "all_routes",
                        "route_map",
                        "to_all_vrfs_all_routes",
                        "to_all_vrfs_route_map",
                    ],
                },
                "route_map": {"type": "str"},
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
