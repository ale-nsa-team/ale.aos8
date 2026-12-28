# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

"""
The arg spec for the aos8_l3_interfaces module
"""


class L3_interfacesArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_l3_interfaces module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "name": {"type": "str", "required": True},
                "address": {"type": "str"},
                "mask": {"type": "str"},
                "type": {"type": "str", "choices": ["vlan", "service", "rtr-port"]},
                "port_id": {"type": "str"},
                "vrf": {"type": "str"},
                "rtr_port": {
                    "type": "dict",
                    "options": {
                        "port": {"type": "str"},
                        "linkagg": {"type": "int"},
                        "tag_mode": {
                            "type": "str",
                            "choices": ["untagged", "tagged"],
                            "default": "untagged",
                        },
                    },
                },
                "anycast_gateway_address": {"type": "str"},
                "local_proxy_arp": {"type": "bool"},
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
