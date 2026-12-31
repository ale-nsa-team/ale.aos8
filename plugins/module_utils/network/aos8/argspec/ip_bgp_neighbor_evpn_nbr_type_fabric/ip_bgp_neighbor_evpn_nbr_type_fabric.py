# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_ip_bgp_neighbor_evpn_nbr_type_fabric module
"""


class IpBgpNeighborEvpnNbrTypeFabricArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_ip_bgp_neighbor_evpn_nbr_type_fabric module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "ip_address": {"type": "str", "required": True},
                "evpn_nbr_type_fabric": {"type": "bool", "default": True},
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
