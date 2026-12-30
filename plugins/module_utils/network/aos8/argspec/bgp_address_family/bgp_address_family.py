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
                        "afi": {"type": "str", "required": True, "choices": ["ipv4", "l2vpn"]},
                        "safi": {"type": "str", "choices": ["unicast", "evpn"]},
                        "vrf": {"type": "str"},
                        "redistribute": {
                            "type": "list",
                            "elements": "dict",
                            "options": {
                                "protocol": {
                                    "type": "str",
                                    "required": True,
                                    "choices": [
                                        "local",
                                        "static",
                                        "rip",
                                        "ospf",
                                        "isis",
                                        "spb-mgmt",
                                        "import",
                                    ],
                                },
                                "route_map": {"type": "str"},
                                "admin_state": {"type": "str", "choices": ["enable", "disable"]},
                            },
                        },
                        "networks": {
                            "type": "list",
                            "elements": "dict",
                            "options": {
                                "prefix": {"type": "str", "required": True},
                                "admin_state": {"type": "str", "choices": ["enable", "disable"]},
                                "community": {"type": "str"},
                                "local_preference": {"type": "int"},
                                "metric": {"type": "int"},
                            },
                        },
                        "aggregate_address": {
                            "type": "list",
                            "elements": "dict",
                            "options": {
                                "prefix": {"type": "str", "required": True},
                                "as_set": {"type": "bool"},
                                "summary_only": {"type": "bool"},
                                "admin_state": {"type": "str", "choices": ["enable", "disable"]},
                                "community": {"type": "str"},
                                "local_preference": {"type": "int"},
                                "metric": {"type": "int"},
                            },
                        },
                        "maximum_paths": {"type": "bool"},
                        "dampening": {
                            "type": "dict",
                            "options": {
                                "set": {"type": "bool"},
                                "half_life": {"type": "int"},
                                "reuse": {"type": "int"},
                                "suppress": {"type": "int"},
                                "max_suppress_time": {"type": "int"},
                            },
                        },
                        "neighbors": {
                            "type": "list",
                            "elements": "dict",
                            "options": {
                                "neighbor_address": {"type": "str", "required": True},
                                "activate": {"type": "bool"},
                                "route_map": {
                                    "type": "dict",
                                    "options": {
                                        "inbound": {"type": "str"},
                                        "outbound": {"type": "str"},
                                    },
                                },
                                "prefix_list": {
                                    "type": "dict",
                                    "options": {
                                        "inbound": {"type": "str"},
                                        "outbound": {"type": "str"},
                                    },
                                },
                                "filter_list": {
                                    "type": "dict",
                                    "options": {
                                        "inbound": {"type": "str"},
                                        "outbound": {"type": "str"},
                                    },
                                },
                                "next_hop_self": {"type": "bool"},
                                "default_originate": {"type": "bool"},
                                "maximum_prefix": {"type": "int"},
                                "soft_reconfiguration": {"type": "bool"},
                                "remove_private_as": {"type": "bool"},
                                "allowas_in": {"type": "int"},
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
