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


class RouteMap(Option):
    """The route map of a neighbor: AOS has the direction after the name."""

    def __init__(self, name, direction):
        super(RouteMap, self).__init__(name, "route-map")
        self.direction = direction

    def read(self, text, entry):
        words = text.split()
        if words[:1] == ["route-map"] and words[-1] == self.direction:
            entry[self.name] = " ".join(words[1:-1]).strip('"')

    def command(self, line, value):
        if value is None:
            return super(RouteMap, self).command(line, None) + " " + self.direction
        return '%s route-map "%s" %s' % (line, value, self.direction)


def policy_list(name, keyword):
    return Option(name, keyword, quoted=True, remove="{line} {keyword} none")


# the values of the dampening and their default values
DAMPENING = (
    ("half_life", 300),
    ("reuse", 200),
    ("suppress", 300),
    ("max_suppress_time", 1800),
)
# the options of the IPv4 address family
ROUTE = (
    Option("community", "community", default="none"),
    Option("local_preference", "local-preference", default=0, kind=int),
    Option("metric", "metric", default=0, kind=int),
    Option("admin_state", "admin-state", default="disable"),
)
AGGREGATE = (
    Option("as_set", "as-set", flag=True),
    Option("summary_only", "summary-only", flag=True),
) + ROUTE
IPV4_NEIGHBOR = (
    Option("activate", "activate-ipv4", flag=True, shown_off=True),
    Option("allowas_in", "allow-as-in", kind=int),
    Option("maximum_prefix", "maximum-prefix", default=5000, kind=int),
    Option("next_hop_self", "next-hop-self", flag=True),
    Option("remove_private_as", "remove-private-as", flag=True),
    Option("soft_reconfiguration", "soft-reconfiguration", flag=True, shown_off=True),
    policy_list("filter_list_inbound", "in-aspathlist"),
    policy_list("filter_list_outbound", "out-aspathlist"),
    policy_list("prefix_list_inbound", "in-prefixlist"),
    policy_list("prefix_list_outbound", "out-prefixlist"),
    RouteMap("route_map_inbound", "in"),
    RouteMap("route_map_outbound", "out"),
    Option("default_originate", "default-originate", flag=True),
)
