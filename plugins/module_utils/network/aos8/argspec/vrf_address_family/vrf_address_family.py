# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_vrf_address_family module
"""


class VrfAddressFamilyArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_vrf_address_family module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "name": {"type": "str", "required": True},
                "address_families": {
                    "type": "list",
                    "elements": "dict",
                    "options": {
                        "afi": {"type": "str", "choices": ["ipv4"], "default": "ipv4"},
                        "distance": {"type": "int"},
                        "export": {
                            "type": "dict",
                            "options": {
                                "route_map": {"type": "str"},
                                "to_all_vrfs": {"type": "bool"},
                            },
                        },
                        "import": {
                            "type": "list",
                            "elements": "dict",
                            "options": {
                                "vrf": {"type": "str"},
                                "evi": {"type": "int"},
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
