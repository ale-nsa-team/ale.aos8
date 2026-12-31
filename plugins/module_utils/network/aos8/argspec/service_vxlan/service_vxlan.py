# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_service_vxlan module
"""


class ServiceVxlanArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_service_vxlan module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "vrf_name": {"type": "str"},
                "vrf_default": {"type": "bool"},
                "service_id": {"type": "int", "required": True},
                "service_id_range_end": {"type": "int"},
                "vxlan_id": {"type": "int"},
                "vxlan_id_range_end": {"type": "int"},
                "vxlan_id_dotted": {"type": "str"},
                "vxlan_id_dotted_range_end": {"type": "str"},
                "description": {"type": "str"},
                "multicast_mode": {"type": "str", "choices": ["tandem", "head-end", "hybrid"]},
                "vlan_xlation": {"type": "str", "choices": ["enable", "disable"]},
                "remove_ingress_tag": {"type": "str", "choices": ["enable", "disable"]},
                "bgp_evpn": {"type": "str", "choices": ["enable", "disable"]},
                "admin_state": {"type": "str", "choices": ["enable", "disable"]},
                "vpn_type": {"type": "str", "choices": ["site-meta-vpn", "fabric-vpn", "default"]},
                "bridge_type": {"type": "str", "choices": ["vlan-based", "enhanced-vlan-bundle"]},
                "broadcast": {"type": "str", "choices": ["enable", "disable"]},
                "unknown_unicast": {"type": "str", "choices": ["enable", "disable"]},
                "unknown_multicast": {"type": "str", "choices": ["enable", "disable"]},
                "oism": {"type": "str", "choices": ["enable", "disable"]},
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
                "igmp_mld_proxy": {
                    "type": "dict",
                    "options": {
                        "enabled": {"type": "bool", "default": True},
                        "igmp_proxy": {"type": "str", "choices": ["enable", "disable"]},
                        "mld_proxy": {"type": "str", "choices": ["enable", "disable"]},
                        "smet_capability": {"type": "str", "choices": ["enable", "disable"]},
                        "smet_on_multihome": {"type": "str", "choices": ["df", "all"]},
                    },
                },
                "route_targets": {
                    "type": "list",
                    "elements": "dict",
                    "options": {
                        "direction": {
                            "type": "str",
                            "required": True,
                            "choices": ["both", "import", "export"],
                        },
                        "value": {"type": "str", "required": True},
                    },
                },
                "redist_source_vrf": {
                    "type": "list",
                    "elements": "dict",
                    "options": {
                        "vrf_name": {"type": "str", "required": True},
                        "route_map": {"type": "str"},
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
