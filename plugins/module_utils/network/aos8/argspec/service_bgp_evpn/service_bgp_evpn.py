# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_service_bgp_evpn module
"""


class ServiceBgpEvpnArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_service_bgp_evpn module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "vrf": {"type": "str"},
                "service_id": {"type": "int", "required": True},
                "bgp_evpn": {"type": "str", "choices": ["enable", "disable"]},
                "igmp_mld_proxy": {"type": "str", "choices": ["enable", "disable"]},
                "proxy_arp": {
                    "type": "dict",
                    "options": {
                        "arp_suppression": {"type": "str", "choices": ["complete", "disable"]},
                        "arp_probe": {"type": "str", "choices": ["enable", "disable"]},
                        "arp_unknown_options": {
                            "type": "str",
                            "choices": ["reply", "forward", "discard"],
                        },
                        "unicast_forward": {"type": "str", "choices": ["enable", "disable"]},
                    },
                },
                "bridge_type": {"type": "str", "choices": ["vlan-based", "enhanced-vlan-bundle"]},
                "vpn_type": {"type": "str", "choices": ["site-meta-vpn", "fabric-vpn", "default"]},
                "broadcast": {"type": "str", "choices": ["enable", "disable"]},
                "unknown_unicast": {"type": "str", "choices": ["enable", "disable"]},
                "unknown_multicast": {"type": "str", "choices": ["enable", "disable"]},
                "redist_source_vrf": {
                    "type": "list",
                    "elements": "dict",
                    "options": {
                        "vrf_name": {"type": "str", "required": True},
                        "route_map": {"type": "str"},
                    },
                },
                "oism": {"type": "str", "choices": ["enable", "disable"]},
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
