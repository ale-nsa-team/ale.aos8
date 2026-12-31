# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ansible_collections.ale.aos8.plugins.modules import aos8_bgp_address_family

from .aos8_module import TestAos8ResourceModule


class TestAos8BgpAddressFamilyModule(TestAos8ResourceModule):
    module = aos8_bgp_address_family
    fixture = "aos8_bgp_address_family.txt"

    ACTIVE = dict(neighbor_address="1.1.1.20", activate=True)

    def family(self, *neighbors, **options):
        return dict(
            address_family=[dict(options, afi="l2vpn", safi="evpn", neighbors=list(neighbors))]
        )

    def test_gathered(self):
        self.assertEqual(self.run_module(state="gathered")["gathered"], self.family(self.ACTIVE))

    def test_gathered_data_given_back_changes_nothing(self):
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=self.family(self.ACTIVE), commands=[])

    def test_not_active_already(self):
        neighbor = dict(neighbor_address="1.1.1.30", activate=False)
        self.run_module(config=self.family(neighbor), commands=[])

    def test_vrf(self):
        self.run_module(
            changed=True,
            config=self.family(dict(neighbor_address="3.3.3.3"), vrf="RED"),
            commands=[
                "vrf RED ip bgp address-family evpn",
                "vrf RED ip bgp neighbor 3.3.3.3 activate-evpn",
            ],
        )

    def test_replaced(self):
        self.run_module(
            changed=True,
            state="replaced",
            config=self.family(dict(neighbor_address="1.1.1.30")),
            commands=[
                "no ip bgp neighbor 1.1.1.20 activate-evpn",
                "ip bgp neighbor 1.1.1.30 activate-evpn",
            ],
        )

    def test_deleted(self):
        self.run_module(state="deleted", config=self.family(vrf="RED"), commands=[])
        commands = ["no ip bgp neighbor 1.1.1.20 activate-evpn", "no ip bgp address-family evpn"]
        self.run_module(changed=True, state="deleted", config=self.family(), commands=commands)

    def test_unknown_neighbor(self):
        self.run_module(failed=True, config=self.family(dict(neighbor_address="3.3.3.3")))

    IPV4 = """
ip bgp maximum-paths
ip bgp dampening half-life 200 reuse 150 suppress 400 max-suppress-time 1000
ip bgp dampening
ip bgp aggregate-address 10.60.0.0 255.252.0.0
ip bgp aggregate-address 10.60.0.0 255.252.0.0 as-set
ip bgp aggregate-address 10.60.0.0 255.252.0.0 admin-state enable
ip bgp network 10.50.0.0 255.255.0.0
ip bgp network 10.50.0.0 255.255.0.0 community 65001:100
ip bgp network 10.50.0.0 255.255.0.0 metric 50
ip bgp neighbor 1.1.1.20 route-map RMIN in
ip bgp neighbor 1.1.1.20 route-map RMOUT out
ip bgp neighbor 1.1.1.20 in-prefixlist PLIN
no ip bgp neighbor 1.1.1.20 soft-reconfiguration
no ip bgp neighbor 1.1.1.30 activate-ipv4
vrf RED no ip bgp neighbor 3.3.3.3 activate-ipv4
vrf RED ip bgp neighbor 3.3.3.3 maximum-prefix 100
ip redist local into bgp all-routes admin-state enable
ip redist local into bgp route-map "TO SPINE" admin-state enable
ip redist static into ospf all-routes admin-state enable
"""
    DAMPENING = dict(set=True, half_life=200, reuse=150, suppress=400, max_suppress_time=1000)

    def ipv4(self, **changes):
        entry = dict(
            afi="ipv4",
            safi="unicast",
            maximum_paths=True,
            dampening=self.DAMPENING,
            aggregate_address=[dict(prefix="10.60.0.0/14", as_set=True, admin_state="enable")],
            networks=[
                dict(prefix="10.50.0.0/16", community="65001:100", metric=50, admin_state="disable")
            ],
            neighbors=[
                dict(
                    neighbor_address="1.1.1.20",
                    activate=True,
                    route_map=dict(inbound="RMIN", outbound="RMOUT"),
                    prefix_list=dict(inbound="PLIN"),
                    soft_reconfiguration=False,
                ),
                dict(neighbor_address="1.1.1.30", activate=False),
            ],
            redistribute=[
                dict(protocol="local", admin_state="enable"),
                dict(protocol="local", route_map="TO SPINE", admin_state="enable"),
            ],
        )
        entry.update(changes)
        return dict((key, value) for key, value in entry.items() if value is not None)

    def families(self, first):
        red = dict(
            afi="ipv4",
            safi="unicast",
            vrf="RED",
            neighbors=[dict(neighbor_address="3.3.3.3", activate=False, maximum_prefix=100)],
        )
        return dict(address_family=[first] + self.family(self.ACTIVE)["address_family"] + [red])

    def test_ipv4_gathered(self):
        self._data += self.IPV4
        config = self.families(self.ipv4())
        self.assertEqual(self.run_module(state="gathered")["gathered"], config)
        for state in ("merged", "replaced", "overridden"):
            self.run_module(state=state, config=config, commands=[])

    def setUp(self):
        super(TestAos8BgpAddressFamilyModule, self).setUp()
        self.start = self._data

    def change(self, state="merged", **changes):
        self._data = self.start + self.IPV4
        self.connection.edit_config.reset_mock()
        entry = dict(changes, afi="ipv4") if state == "merged" else self.ipv4(**changes)
        config = dict(address_family=[entry])
        return self.run_module(changed=True, state=state, config=config)["commands"]

    def test_ipv4_routes(self):
        line = "ip bgp network 10.50.0.0 255.255.0.0"
        network = dict(prefix="10.50.0.0/16", local_preference=9, admin_state="enable")
        commands = [line + " local-preference 9", line + " admin-state enable"]
        self.assertEqual(self.change(networks=[network]), commands)
        commands = [line + " metric 0", line + " community none", line + " admin-state enable"]
        self.assertEqual(self.change("replaced", networks=[dict(prefix="10.50.0.0/16")]), commands)
        new = "ip bgp network 10.7.0.0 255.255.255.0"
        commands = [new, new + " admin-state enable"]
        self.assertEqual(self.change(networks=[dict(prefix="10.7.0.0/24")]), commands)
        self.assertEqual(self.change("replaced", networks=None), ["no " + line])

    def test_ipv4_dampening(self):
        off, on = "no ip bgp dampening", "ip bgp dampening"
        default = "ip bgp dampening half-life 300 reuse 200 suppress 300 max-suppress-time 1800"
        self.assertEqual(self.change(dampening=dict(set=True)), [off, default, on])
        self.assertEqual(self.change(dampening=dict(self.DAMPENING, set=False)), [off])
        commands = ["no ip bgp maximum-paths", off, default]
        self.assertEqual(self.change("replaced", dampening=None, maximum_paths=None), commands)

    def test_ipv4_dampening_is_enabled_by_its_own_line(self):
        for line, enabled in (
            ("ip bgp dampening", True),
            ("ip bgp dampening half-life 300", False),
        ):
            self._data = self.start + line + "\n"
            family = self.run_module(state="gathered")["gathered"]["address_family"][0]
            values = dict(
                set=enabled, half_life=300, reuse=200, suppress=300, max_suppress_time=1800
            )
            self.assertEqual(family, dict(afi="ipv4", safi="unicast", dampening=values))
            config = dict(address_family=[family])
            self.run_module(config=config, commands=[])

    def test_ipv4_neighbors(self):
        line = "ip bgp neighbor 1.1.1.20 "
        neighbor = dict(neighbor_address="1.1.1.20", route_map=dict(outbound="NEW"))
        self.assertEqual(self.change(neighbors=[neighbor]), [line + 'route-map "NEW" out'])
        commands = [
            "ip bgp neighbor 1.1.1.30 activate-ipv4",
            "no " + line + "route-map in",
            line + "in-prefixlist none",
            line + "soft-reconfiguration",
            line + 'route-map "NEW" out',
        ]
        self.assertEqual(self.change("replaced", neighbors=[neighbor]), commands)

    def test_ipv4_route_maps_stay_when_all_routes_goes(self):
        routes = [dict(protocol="local", route_map="TO SPINE")]
        commands = [
            "no ip redist local into bgp all-routes",
            'ip redist local into bgp route-map "TO SPINE" admin-state enable',
        ]
        self.assertEqual(self.change("replaced", redistribute=routes), commands)

    def test_ipv4_deleted(self):
        self._data += self.IPV4
        commands = [
            "vrf RED ip bgp neighbor 3.3.3.3 maximum-prefix 5000",
            "vrf RED ip bgp neighbor 3.3.3.3 activate-ipv4",
        ]
        config = dict(address_family=[dict(afi="ipv4", vrf="RED")])
        self.run_module(changed=True, state="deleted", config=config, commands=commands)
        self.connection.edit_config.reset_mock()
        commands = self.run_module(changed=True, state="deleted")["commands"]
        self.assertIn("no ip bgp address-family evpn", commands)
        self.assertIn("no ip bgp aggregate-address 10.60.0.0 255.252.0.0", commands)
        self.assertEqual([line for line in commands if "ospf" in line], [])

    def test_overridden_removes_ipv4(self):
        self._data += self.IPV4
        config = self.family(self.ACTIVE)
        commands = self.run_module(changed=True, state="overridden", config=config)["commands"]
        self.assertIn("no ip bgp maximum-paths", commands)
        self.assertNotIn("no ip bgp address-family evpn", commands)

    def test_refused_values(self):
        bad = [
            (dict(afi="ipv4", safi="evpn"), "safi is unicast"),
            (dict(afi="l2vpn", maximum_paths=True), "maximum_paths: only with afi ipv4"),
            (dict(afi="l2vpn", neighbors=[dict(self.ACTIVE, next_hop_self=True)]), "next_hop_self"),
            (dict(afi="ipv4", networks=[dict(prefix="10.1.0.0")]), "is not a prefix"),
            (dict(afi="ipv4", aggregate_address=[dict(prefix="10.1.0.0/33")]), "is not a prefix"),
            (dict(afi="ipv4", neighbors=[dict(neighbor_address="9.9.9.9")]), "does not exist"),
            (
                dict(afi="ipv4", neighbors=[dict(self.ACTIVE, route_map=dict(inbound="A B"))]),
                "a space",
            ),
        ]
        for entry, text in bad:
            result = self.run_module(failed=True, config=dict(address_family=[entry]))
            self.assertIn(text, result["msg"])
