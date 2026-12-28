# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_bgp_address_family module
"""


class BgpAddressFamilyArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_bgp_address_family module"""

    argument_spec = {
        "config": {
            "type": "dict",
            "options": {
                "address_family": {
                    "type": "list",
                    "elements": "dict",
                    "options": {
                        "afi": {"type": "str", "required": True, "choices": ["l2vpn"]},
                        "safi": {"type": "str", "choices": ["evpn"], "default": "evpn"},
                        "vrf": {"type": "str"},
                        "neighbors": {
                            "type": "list",
                            "elements": "dict",
                            "options": {
                                "neighbor_address": {"type": "str", "required": True},
                                "activate": {"type": "bool"},
                            },
                        },
                    },
                }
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
