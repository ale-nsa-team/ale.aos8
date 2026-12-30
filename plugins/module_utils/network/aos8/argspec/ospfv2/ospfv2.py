# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

"""
The arg spec for the aos8_ospfv2 module
"""


class OspfV2_Args(object):  # pylint: disable=R0903
    """The arg spec for the aos8_ospfv2 module"""

    argument_spec = {
        "config": {
            "type": "dict",
            "options": {
                "router_id": {"type": "str"},
                "admin_state": {"type": "str", "choices": ["enable", "disable"]},
                "areas": {
                    "type": "list",
                    "elements": "dict",
                    "options": {
                        "area_id": {"type": "str", "required": True},
                        "type": {"type": "str", "choices": ["normal", "stub", "nssa"]},
                        "summary": {"type": "str", "choices": ["enable", "disable"]},
                        "default_metric": {"type": "bool"},
                        "interfaces": {
                            "type": "list",
                            "elements": "dict",
                            "options": {
                                "interface": {"type": "str", "required": True},
                                "admin_state": {"type": "str", "choices": ["enable", "disable"]},
                            },
                        },
                    },
                },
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
                                "isis",
                                "bgp",
                                "spb-mgmt",
                                "import",
                            ],
                        },
                        "route_map": {"type": "str"},
                        "admin_state": {"type": "str", "choices": ["enable", "disable"]},
                    },
                },
                "bfd": {"type": "bool"},
                "timers": {
                    "type": "dict",
                    "options": {
                        "spf": {
                            "type": "dict",
                            "options": {"delay": {"type": "int"}, "hold": {"type": "int"}},
                        },
                    },
                },
                "vrfs": {
                    "type": "list",
                    "elements": "dict",
                    "options": {
                        "vrf": {"type": "str", "required": True},
                        "router_id": {"type": "str"},
                        "admin_state": {"type": "str", "choices": ["enable", "disable"]},
                        "areas": {
                            "type": "list",
                            "elements": "dict",
                            "options": {
                                "area_id": {"type": "str", "required": True},
                                "type": {"type": "str", "choices": ["normal", "stub", "nssa"]},
                                "summary": {"type": "str", "choices": ["enable", "disable"]},
                                "default_metric": {"type": "bool"},
                                "interfaces": {
                                    "type": "list",
                                    "elements": "dict",
                                    "options": {
                                        "interface": {"type": "str", "required": True},
                                        "admin_state": {
                                            "type": "str",
                                            "choices": ["enable", "disable"],
                                        },
                                    },
                                },
                            },
                        },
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
                                        "isis",
                                        "bgp",
                                        "spb-mgmt",
                                        "import",
                                    ],
                                },
                                "route_map": {"type": "str"},
                                "admin_state": {"type": "str", "choices": ["enable", "disable"]},
                            },
                        },
                        "bfd": {"type": "bool"},
                        "timers": {
                            "type": "dict",
                            "options": {
                                "spf": {
                                    "type": "dict",
                                    "options": {"delay": {"type": "int"}, "hold": {"type": "int"}},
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
