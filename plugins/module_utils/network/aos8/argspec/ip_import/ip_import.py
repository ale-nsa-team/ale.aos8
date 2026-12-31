# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_ip_import module
"""


class IpImportArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_ip_import module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "dest_vrf_name": {"type": "str"},
                "source_type": {"type": "str", "required": True, "choices": ["vrf", "isid", "evi"]},
                "src_vrf_name": {"type": "str"},
                "src_vrf_default": {"type": "bool"},
                "isid": {"type": "int"},
                "evi": {"type": "int"},
                "all_routes": {"type": "bool"},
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
