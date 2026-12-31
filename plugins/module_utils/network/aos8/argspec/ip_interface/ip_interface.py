# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_ip_interface module
"""


class IpInterfaceArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_ip_interface module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "vrf_name": {"type": "str"},
                "default": {"type": "bool"},
                "if_name": {"type": "str", "required": True},
                "interface_type": {
                    "type": "str",
                    "choices": ["standard", "emp", "master_emp", "local_chassis"],
                    "default": "standard",
                },
                "chassis_id": {"type": "str"},
                "address": {"type": "str"},
                "vip_address": {"type": "str"},
                "mask": {"type": "str"},
                "admin_state": {"type": "str", "choices": ["enable", "disable"]},
                "vlan": {"type": "int"},
                "service": {"type": "int"},
                "mapped_cvlan": {"type": "int"},
                "forward": {"type": "bool"},
                "local_proxy_arp": {"type": "bool"},
                "encapsulation": {"type": "str", "choices": ["eth2", "snap"]},
                "primary": {"type": "bool"},
                "ifindex": {"type": "int"},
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
