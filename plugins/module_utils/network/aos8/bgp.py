# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The options of BGP, for the modules aos8_bgp_global and aos8_bgp_address_family
"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type


from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.options import Option

COMMAND = "show configuration snapshot bgp"
STATE = ("enable", "disable")

# AOS refuses a cluster ID without route reflection
GLOBAL = (
    Option("as_number", "autonomous-system", default="1"),
    Option("evpn_fabric_as_number", "evpn-fabric-autonomous-system"),
    Option(
        "evpn_interop_vtep_discovery",
        "evpn interop remote-vtep-discovery mac-ip-prefix-routes",
        words=STATE,
    ),
    Option("client_to_client_reflection", "client-to-client reflection", flag=True),
    Option("cluster_id", "cluster-id", default="0.0.0.0"),
    Option("bfd", "bfd-state", words=STATE),
    Option("admin_state", "admin-state", default="disable"),
)
NEIGHBOR = (
    Option("remote_as", "remote-as", default="1"),
    Option("update_source", "update-source", quoted=True, remove="{line} {keyword}"),
    Option("peer_type", "evpn-nbr-type-fabric", flag=True),
    Option("route_reflector_client", "route-reflector-client", flag=True),
    Option("ebgp_multihop", "ebgp-multihop", kind=int),
    Option("ttl_security", "ttl-security", remove="{line} no {keyword}", kind=int),
    Option("timers", "timers", default="30 90"),
    Option("bfd", "bfd-state", words=STATE),
    Option("admin_state", "admin-state", default="disable"),
)
ACTIVATE = Option("activate", "activate-evpn", flag=True)
EVPN = Option("evpn", "address-family evpn", flag=True)
