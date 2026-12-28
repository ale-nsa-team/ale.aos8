# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_service_vxlan config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service import (
    Aos8ServiceOptionsBase,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service_bgp_evpn.service_bgp_evpn import (
    ServiceBgpEvpn,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service_bgp_evpn_route_target.service_bgp_evpn_route_target import (
    ServiceBgpEvpnRouteTarget,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service_igmp_mld_proxy.service_igmp_mld_proxy import (
    ServiceIgmpMldProxy,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service import vnid


class ServiceVxlan(Aos8ServiceOptionsBase):
    """The aos8_service_vxlan config class"""

    RESOURCE = "service_vxlan"
    CREATES = True
    KEPT = ("bgp_evpn", "vlan_xlation", "remove_ingress_tag")
    OPTIONS = (
        ("bgp_evpn", "bgp-evpn", "disable", False),
        ("multicast_mode", "multicast-mode", "hybrid", True),
        ("description", "description", None, False),
        ("vlan_xlation", "vlan-xlation", "disable", False),
        ("remove_ingress_tag", "remove-ingress-tag", "disable", False),
        ("vpn_type", "vpn-type", "default", False),
        ("admin_state", "admin-state", "enable", False),
    )

    EVPN = (
        "bridge_type",
        "broadcast",
        "unknown_unicast",
        "unknown_multicast",
        "oism",
        "proxy_arp",
        "igmp_mld_proxy",
        "route_targets",
        "redist_source_vrf",
    )

    def __init__(self, module):
        super(ServiceVxlan, self).__init__(module)
        # the classes that write the commands of the EVPN options
        self.settings = ServiceBgpEvpn(module)
        self.targets = ServiceBgpEvpnRouteTarget(module)
        self.proxy = ServiceIgmpMldProxy(module)

    def _parts(self, item):
        """The EVPN options, in the form that each of these classes uses."""
        base = {"service_id": item["service_id"], "vrf_name": item.get("vrf_name")}
        keys = (
            "vpn_type",
            "bridge_type",
            "broadcast",
            "unknown_unicast",
            "unknown_multicast",
            "oism",
            "proxy_arp",
        )
        self.settings.services = self.services
        settings = dict(base, bgp_evpn="enable", redist_source_vrf=item.get("redist_source_vrf"))
        settings.update((key, item[key]) for key in keys if item.get(key))
        proxy = dict(item.get("igmp_mld_proxy") or {"enabled": False})
        # the proxy has its own class
        settings["igmp_mld_proxy"] = "disable"
        proxy["igmp_mld_proxy"] = "enable" if proxy.pop("enabled", True) else "disable"
        return (
            (self.settings, self.settings.normalize(settings)),
            (
                self.targets,
                self.targets.normalize(dict(base, route_targets=item.get("route_targets"))),
            ),
            (self.proxy, self.proxy.normalize(dict(base, **proxy))),
        )

    def _evpn_commands(self, want, have):
        if want.get("bgp_evpn") != "enable":
            return []
        commands = []
        old = self._parts(have or {"service_id": want["service_id"]})
        for (part, new), (_part, current) in zip(self._parts(want), old):
            part.services = self.services
            if not have and part is self.settings:
                # the command that creates the service has the type of VPN
                current = dict(current, vpn_type=new.get("vpn_type", "default"))
            if part.comparable(new) != part.comparable(current):
                commands += part.set_commands(new, current)
        return commands

    def build_commands(self, state, want, have):
        services = self.to_the_access_ports()
        for item in have:
            if item["service_id"] in services:
                options = item.get("proxy_arp") or {}
                item["proxy_arp"] = dict(options, arp_suppression="towards-network")
        if state == "merged":
            found = dict((item["service_id"], item) for item in have)
            for item in want:
                self._merge(item, found.get(item["service_id"], {}))
        return super(ServiceVxlan, self).build_commands(state, want, have)

    @staticmethod
    def _merge(item, have):
        for name, key in (("route_targets", None), ("redist_source_vrf", "vrf_name")):
            if item.get(name) and have.get(name):
                new = item[name]
                names = [value[key] for value in new] if key else []
                kept = [
                    value
                    for value in have[name]
                    if value not in new and (not key or value[key] not in names)
                ]
                item[name] = kept + new
        for name in ("igmp_mld_proxy", "proxy_arp"):
            if item.get(name) and have.get(name):
                item[name] = dict(have[name], **item[name])

    def validate(self, item):
        given = [name for name in self.EVPN if item.get(name)]
        if given and item.get("bgp_evpn") != "enable":
            self._module.fail_json(
                msg="service %s: %s needs bgp_evpn" % (item["service_id"], given[0]),
            )

    def flatten(self, config):
        items = []
        for entry in super(ServiceVxlan, self).flatten(config):
            services = self._range(entry.pop("service_id"), entry.pop("service_id_range_end", None))
            first, last = entry.pop("vxlan_id", None), entry.pop("vxlan_id_range_end", None)
            dotted, dotted_last = entry.pop("vxlan_id_dotted", None), entry.pop(
                "vxlan_id_dotted_range_end", None
            )
            first = first or (vnid(dotted) if dotted else None)
            last = last or (vnid(dotted_last) if dotted_last else None)
            networks = self._range(first, last) if first else [None] * len(services)
            if len(networks) != len(services):
                self._module.fail_json(
                    msg="%d services and %d network identifiers" % (len(services), len(networks)),
                )
            for service, network in zip(services, networks):
                items.append(dict(entry, service_id=service, vxlan_id=network))
        return items

    @staticmethod
    def _range(first, last):
        return list(range(first, (last or first) + 1))

    def comparable(self, item):
        values = super(ServiceVxlan, self).comparable(item)
        if values["bgp_evpn"] == "enable" and "vlan_xlation" not in item:
            values["vlan_xlation"] = "enable"
        if values["bgp_evpn"] == "enable":
            values["evpn"] = [part.comparable(options) for part, options in self._parts(item)]
        return values

    def check_service(self, item):
        super(ServiceVxlan, self).check_service(item)
        number = item["service_id"]
        service = self.services.get(number)
        if service and service["kind"] != "vxlan":
            self._module.fail_json(msg="service %s is a %s service" % (number, service["kind"]))
        if service and item["vxlan_id"] is None:
            item["vxlan_id"] = int(service["number"])
        if item["vxlan_id"] is None:
            self._module.fail_json(msg="service %s needs vxlan_id" % number)
        if service and item["vxlan_id"] != int(service["number"]):
            values = (number, service["number"], item["vxlan_id"])
            self._module.fail_json(
                msg="service %s has the network identifier %s, it cannot change to %s" % values
            )

    def set_commands(self, want, have):
        number = want["service_id"]
        if have:
            # the type of VPN changes with the other EVPN options, in the order that AOS needs
            evpn = want.get("bgp_evpn") == "enable" and have.get("bgp_evpn") == "enable"
            commands = self.changes(
                dict(want, vpn_type=have.get("vpn_type", "default")) if evpn else want, have
            )
        else:
            text = " vxlan vnid %s%s" % (want["vxlan_id"], self.options(want))
            commands = [self.command(want, text)]
        # what the switch has once these commands are sent
        enabled = want.get("admin_state", "enable") == "enable"
        name = self.services.get(number, want).get("vrf_name")
        self.services = dict(self.services)
        self.services[number] = {"vrf_name": name, "enabled": enabled, "kind": "vxlan"}
        return commands + self._evpn_commands(want, have)

    def delete_commands(self, have):
        # the entries are removed first: a service does not take them away
        commands = [
            self.command(have, " redist source-vrf %s" % value["vrf_name"], remove=True)
            for value in have.get("redist_source_vrf") or []
        ]
        return commands + [self.command(have, "", remove=True)]
