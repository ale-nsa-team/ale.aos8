# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_bgp_global module
"""


class BgpGlobalArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_bgp_global module"""

    argument_spec = {
        "config": {
            "type": "dict",
            "options": {
                "router_id": {"type": "str"},
                "as_number": {"type": "str"},
                "evpn_fabric_as_number": {"type": "str"},
                "evpn_interop_vtep_discovery": {"type": "bool"},
                "client_to_client_reflection": {"type": "bool"},
                "cluster_id": {"type": "str"},
                "bfd": {"type": "bool"},
                "admin_state": {"type": "str", "choices": ["enable", "disable"]},
                "neighbors": {
                    "type": "list",
                    "elements": "dict",
                    "options": {
                        "neighbor_address": {"type": "str", "required": True},
                        "remote_as": {"type": "str"},
                        "update_source": {"type": "str"},
                        "peer_type": {"type": "str", "choices": ["fabric", "default"]},
                        "route_reflector_client": {"type": "bool"},
                        "ebgp_multihop": {"type": "int"},
                        "ttl_security": {"type": "int"},
                        "timers": {
                            "type": "dict",
                            "options": {
                                "keepalive": {"type": "int", "required": True},
                                "holdtime": {"type": "int", "required": True},
                            },
                        },
                        "bfd": {"type": "bool"},
                        "admin_state": {"type": "str", "choices": ["enable", "disable"]},
                    },
                },
                "vrfs": {
                    "type": "list",
                    "elements": "dict",
                    "options": {
                        "vrf": {"type": "str", "required": True},
                        "router_id": {"type": "str"},
                        "as_number": {"type": "str"},
                        "evpn_fabric_as_number": {"type": "str"},
                        "evpn_interop_vtep_discovery": {"type": "bool"},
                        "client_to_client_reflection": {"type": "bool"},
                        "cluster_id": {"type": "str"},
                        "bfd": {"type": "bool"},
                        "admin_state": {"type": "str", "choices": ["enable", "disable"]},
                        "neighbors": {
                            "type": "list",
                            "elements": "dict",
                            "options": {
                                "neighbor_address": {"type": "str", "required": True},
                                "remote_as": {"type": "str"},
                                "update_source": {"type": "str"},
                                "peer_type": {"type": "str", "choices": ["fabric", "default"]},
                                "route_reflector_client": {"type": "bool"},
                                "ebgp_multihop": {"type": "int"},
                                "ttl_security": {"type": "int"},
                                "timers": {
                                    "type": "dict",
                                    "options": {
                                        "keepalive": {"type": "int", "required": True},
                                        "holdtime": {"type": "int", "required": True},
                                    },
                                },
                                "bfd": {"type": "bool"},
                                "admin_state": {"type": "str", "choices": ["enable", "disable"]},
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
