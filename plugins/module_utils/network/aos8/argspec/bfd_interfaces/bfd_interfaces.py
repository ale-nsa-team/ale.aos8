# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_bfd_interfaces module
"""


class BfdInterfacesArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_bfd_interfaces module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "name": {"type": "str", "required": True},
                "vrf": {"type": "str"},
                "transmit": {"type": "int"},
                "receive": {"type": "int"},
                "multiplier": {"type": "int"},
                "echo_interval": {"type": "int"},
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
