# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_ip_ospf_interface_type module
"""


class IpOspfInterfaceTypeArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_ip_ospf_interface_type module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "vrf_name": {"type": "str"},
                "default": {"type": "bool"},
                "interface_name": {"type": "str", "required": True},
                "interface_type": {
                    "type": "str",
                    "choices": [
                        "point-to-point",
                        "point-to-multipoint",
                        "broadcast",
                        "non-broadcast",
                    ],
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
