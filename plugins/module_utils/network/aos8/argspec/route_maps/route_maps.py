# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_route_maps module
"""


class RouteMapsArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_route_maps module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "vrf": {"type": "str"},
                "route_map": {"type": "str", "required": True},
                "entries": {
                    "type": "list",
                    "elements": "dict",
                    "options": {
                        "sequence": {"type": "int", "required": True},
                        "action": {"type": "str", "choices": ["permit", "deny"]},
                        "match": {
                            "type": "dict",
                            "options": {
                                "ip": {
                                    "type": "dict",
                                    "options": {
                                        "address": {
                                            "type": "dict",
                                            "options": {
                                                "prefix_lists": {"type": "list", "elements": "str"},
                                                "prefixes": {
                                                    "type": "list",
                                                    "elements": "dict",
                                                    "options": {
                                                        "prefix": {"type": "str", "required": True},
                                                        "action": {
                                                            "type": "str",
                                                            "choices": ["permit", "deny"],
                                                        },
                                                        "le": {"type": "int"},
                                                        "aggregate": {"type": "bool"},
                                                    },
                                                },
                                            },
                                        },
                                        "next_hop": {
                                            "type": "dict",
                                            "options": {
                                                "prefix_lists": {"type": "list", "elements": "str"},
                                                "prefixes": {
                                                    "type": "list",
                                                    "elements": "dict",
                                                    "options": {
                                                        "prefix": {"type": "str", "required": True},
                                                        "action": {
                                                            "type": "str",
                                                            "choices": ["permit", "deny"],
                                                        },
                                                    },
                                                },
                                            },
                                        },
                                    },
                                },
                                "ipv6": {
                                    "type": "dict",
                                    "options": {
                                        "address": {
                                            "type": "dict",
                                            "options": {
                                                "prefix_lists": {"type": "list", "elements": "str"},
                                                "prefixes": {
                                                    "type": "list",
                                                    "elements": "dict",
                                                    "options": {
                                                        "prefix": {"type": "str", "required": True},
                                                        "action": {
                                                            "type": "str",
                                                            "choices": ["permit", "deny"],
                                                        },
                                                        "le": {"type": "int"},
                                                        "aggregate": {"type": "bool"},
                                                    },
                                                },
                                            },
                                        },
                                        "next_hop": {
                                            "type": "dict",
                                            "options": {
                                                "prefix_lists": {"type": "list", "elements": "str"},
                                                "prefixes": {
                                                    "type": "list",
                                                    "elements": "dict",
                                                    "options": {
                                                        "prefix": {"type": "str", "required": True},
                                                        "action": {
                                                            "type": "str",
                                                            "choices": ["permit", "deny"],
                                                        },
                                                    },
                                                },
                                            },
                                        },
                                    },
                                },
                                "interfaces": {"type": "list", "elements": "str"},
                                "ipv6_interfaces": {"type": "list", "elements": "str"},
                                "metrics": {
                                    "type": "list",
                                    "elements": "dict",
                                    "options": {
                                        "value": {"type": "int", "required": True},
                                        "deviation": {"type": "int"},
                                    },
                                },
                                "route_types": {
                                    "type": "list",
                                    "elements": "str",
                                    "choices": [
                                        "internal",
                                        "external",
                                        "type-1",
                                        "type-2",
                                        "level-1",
                                        "level-2",
                                    ],
                                },
                                "source_protocol": {
                                    "type": "list",
                                    "elements": "str",
                                    "choices": ["local", "static", "rip", "ospf", "isis", "bgp"],
                                },
                                "tags": {"type": "list", "elements": "int"},
                                "route_names": {"type": "list", "elements": "str"},
                            },
                        },
                        "set": {
                            "type": "dict",
                            "options": {
                                "metric": {
                                    "type": "dict",
                                    "options": {
                                        "value": {"type": "int"},
                                        "effect": {
                                            "type": "str",
                                            "choices": ["add", "subtract", "replace", "none"],
                                        },
                                    },
                                },
                                "metric_type": {
                                    "type": "str",
                                    "choices": ["internal", "external", "type-1", "type-2"],
                                },
                                "tag": {"type": "int"},
                                "community": {
                                    "type": "dict",
                                    "options": {"number": {"type": "list", "elements": "str"}},
                                },
                                "local_preference": {"type": "int"},
                                "level": {
                                    "type": "str",
                                    "choices": ["level-1", "level-2", "level-1-2"],
                                },
                                "ip": {
                                    "type": "dict",
                                    "options": {
                                        "next_hop": {
                                            "type": "dict",
                                            "options": {"address": {"type": "str"}},
                                        }
                                    },
                                },
                                "ipv6": {
                                    "type": "dict",
                                    "options": {
                                        "next_hop": {
                                            "type": "dict",
                                            "options": {"address": {"type": "str"}},
                                        }
                                    },
                                },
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
