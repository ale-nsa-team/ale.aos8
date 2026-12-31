# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_lldp_global module
"""


class LldpGlobalArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_lldp_global module"""

    argument_spec = {
        "config": {
            "type": "dict",
            "options": {
                "enabled": {"type": "bool"},
                "timer": {"type": "int"},
                "hold_multiplier": {"type": "int"},
                "reinit": {"type": "int"},
                "tlv_select": {
                    "type": "dict",
                    "options": {
                        "management_address": {"type": "bool"},
                        "port_description": {"type": "bool"},
                        "system_capabilities": {"type": "bool"},
                        "system_description": {"type": "bool"},
                        "system_name": {"type": "bool"},
                        "port_vlan": {"type": "bool"},
                        "vlan_name": {"type": "bool"},
                    },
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
