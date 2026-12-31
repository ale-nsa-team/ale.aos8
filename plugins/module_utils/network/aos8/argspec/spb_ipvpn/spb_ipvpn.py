# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_spb_ipvpn module
"""


class SpbIpvpnArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_spb_ipvpn module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "isid": {"type": "int", "required": True},
                "address_families": {
                    "type": "list",
                    "elements": "dict",
                    "options": {
                        "afi": {"type": "str", "choices": ["ipv4"], "default": "ipv4"},
                        "binds": {
                            "type": "list",
                            "elements": "dict",
                            "options": {
                                "vrf": {"type": "str", "required": True},
                                "gateway": {"type": "str", "required": True},
                                "route_map": {"type": "str"},
                            },
                        },
                        "redistribute": {
                            "type": "list",
                            "elements": "dict",
                            "options": {
                                "vrf": {"type": "str"},
                                "isid": {"type": "int"},
                                "route_map": {"type": "str"},
                            },
                        },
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
