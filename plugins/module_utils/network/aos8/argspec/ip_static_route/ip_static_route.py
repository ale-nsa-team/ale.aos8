# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_ip_static_route module
"""


class IpStaticRouteArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_ip_static_route module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "destination": {"type": "str", "required": True},
                "gateway": {"type": "str"},
                "null_route": {"type": "bool", "default": False},
                "interface": {"type": "str"},
                "follows": {"type": "str"},
                "tag": {"type": "int"},
                "name": {"type": "str"},
                "metric": {"type": "int"},
                "vrf_name": {"type": "str"},
                "default": {"type": "bool"},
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
