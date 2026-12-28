# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_ospf_interfaces module
"""


class OspfInterfacesArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_ospf_interfaces module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "name": {"type": "str", "required": True},
                "vrf": {"type": "str"},
                "area_id": {"type": "str"},
                "network": {
                    "type": "str",
                    "choices": [
                        "broadcast",
                        "point-to-point",
                        "non-broadcast",
                        "point-to-multipoint",
                    ],
                },
                "cost": {"type": "int"},
                "priority": {"type": "int"},
                "hello_interval": {"type": "int"},
                "dead_interval": {"type": "int"},
                "retransmit_interval": {"type": "int"},
                "transmit_delay": {"type": "int"},
                "bfd": {"type": "bool"},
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
