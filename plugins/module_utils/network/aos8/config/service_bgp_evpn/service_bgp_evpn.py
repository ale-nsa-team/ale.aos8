# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_service_bgp_evpn config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service import (
    Aos8ServiceOptionsBase,
)


class ServiceBgpEvpn(Aos8ServiceOptionsBase):
    """The aos8_service_bgp_evpn config class"""

    RESOURCE = "service_bgp_evpn"
    KEPT = ("bgp_evpn",)
    # in the order that AOS needs to make a service a fabric service
    OPTIONS = (
        ("bgp_evpn", "bgp-evpn", "disable", False),
        ("bridge_type", "bridge-type", "enhanced-vlan-bundle", True),
        ("vpn_type", "vpn-type", "default", False),
        ("oism", "oism", "disable", False),
        ("broadcast", "bgp-evpn broadcast", "enable", False),
        ("unknown_unicast", "bgp-evpn unknown-unicast", "disable", False),
        ("unknown_multicast", "bgp-evpn unknown-multicast", "enable", False),
        ("igmp_mld_proxy", "igmp-mld-proxy", "disable", False),
        ("arp_suppression", "proxy-arp arp-suppression", "complete", False),
        ("arp_probe", "proxy-arp arp-probe", "enable", False),
        ("arp_unknown_options", "proxy-arp arp-unknown-options", "discard", False),
        ("unicast_forward", "proxy-arp arp-unknown-options unicast-forward", "disable", False),
    )

    def normalize(self, item):
        item = super(ServiceBgpEvpn, self).normalize(item)
        redist = item.pop("redist_source_vrf", None) or []
        item["redist"] = dict((entry["vrf_name"], entry.get("route_map")) for entry in redist)
        item.update(item.pop("proxy_arp", None) or {})
        return item

    def comparable(self, item):
        return dict(super(ServiceBgpEvpn, self).comparable(item), redist=self.sources(item))

    def sources(self, item):
        """The source VRFs that AOS keeps in its configuration."""
        return dict(
            (name, route_map)
            for name, route_map in (item.get("redist") or {}).items()
            if route_map or not self.own_vrf(item, name)
        )

    def build_commands(self, state, want, have):
        services = self.to_the_access_ports()
        for item in have:
            if item["service_id"] in services:
                item["arp_suppression"] = "towards-network"
        if state == "merged":
            found = dict((item["service_id"], item["redist"]) for item in have)
            for item in want:
                item["redist"] = dict(found.get(item["service_id"], {}), **item["redist"])
        return super(ServiceBgpEvpn, self).build_commands(state, want, have)

    def set_commands(self, want, have):
        if want.get("vpn_type", "default") == "default":
            # and in the opposite order for the way back
            first = ("bgp_evpn", "oism", "vpn_type")
            self.OPTIONS = sorted(
                type(self).OPTIONS,
                key=lambda option: first.index(option[0]) if option[0] in first else len(first),
            )
        else:
            self.OPTIONS = type(self).OPTIONS
        # a fabric service announces the routes, so they are removed first and added last
        new, old = self.sources(want), self.sources(have) if have else {}
        text = " redist source-vrf %s"
        removed = [
            self.command(want, text % name, remove=True)
            for name in old
            if name not in new or new[name] != old[name]
        ]
        added = [
            self.command(
                want, text % name + (" route-map %s" % new[name] if new[name] else " all-routes")
            )
            for name in new
            if name not in old or new[name] != old[name]
        ]
        return removed + self.changes(want, have) + added

    def delete_commands(self, have):
        back = dict(
            (key, have[key]) for key in ("service_id", "vrf_name", "bgp_evpn") if key in have
        )
        return self.set_commands(back, have)
