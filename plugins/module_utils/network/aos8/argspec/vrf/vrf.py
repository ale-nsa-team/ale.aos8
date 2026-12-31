# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_vrf module
"""


class VrfArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_vrf module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "vrf_name": {"type": "str", "required": True},
                "create": {"type": "bool", "default": True},
                "profile": {"type": "str", "choices": ["max", "low"]},
                "no_autoload_vrrp": {"type": "bool"},
                "default": {"type": "bool", "default": False},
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
