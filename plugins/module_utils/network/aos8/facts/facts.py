# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The facts class for aos8
this file validates each subset of facts and selectively
calls the appropriate facts gathering function
"""

from ansible_collections.ansible.netcommon.plugins.module_utils.network.common.facts.facts import (
    FactsBase,
)

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.bfd_global.bfd_global import (
    BfdGlobalFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.bfd_interfaces.bfd_interfaces import (
    BfdInterfacesFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.bgp.bgp import (
    Bgp_Facts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.bgp_address_family.bgp_address_family import (
    BgpAddressFamilyFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.bgp_global.bgp_global import (
    BgpGlobalFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.evpn_global.evpn_global import (
    EvpnGlobalFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.hostname.hostname import (
    HostnameFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.igmp_snooping.igmp_snooping import (
    IgmpSnoopingFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.interfaces.interfaces import (
    InterfacesFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_anycast_gateway_mac.ip_anycast_gateway_mac import (
    IpAnycastGatewayMacFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bfd_admin_state.ip_bfd_admin_state import (
    IpBfdAdminStateFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bfd_echo_interval.ip_bfd_echo_interval import (
    IpBfdEchoIntervalFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bfd_interface.ip_bfd_interface import (
    IpBfdInterfaceFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bfd_interface_admin_state.ip_bfd_interface_admin_state import (
    IpBfdInterfaceAdminStateFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bfd_receive.ip_bfd_receive import (
    IpBfdReceiveFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bfd_transmit.ip_bfd_transmit import (
    IpBfdTransmitFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bgp_address_family_evpn.ip_bgp_address_family_evpn import (
    IpBgpAddressFamilyEvpnFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bgp_admin_state.ip_bgp_admin_state import (
    IpBgpAdminStateFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bgp_autonomous_system.ip_bgp_autonomous_system import (
    IpBgpAutonomousSystemFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bgp_bfd_state.ip_bgp_bfd_state import (
    IpBgpBfdStateFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bgp_client_to_client_reflection.ip_bgp_client_to_client_reflection import (
    IpBgpClientToClientReflectionFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bgp_cluster_id.ip_bgp_cluster_id import (
    IpBgpClusterIdFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bgp_evpn_fabric_autonomous_system.ip_bgp_evpn_fabric_autonomous_system import (
    IpBgpEvpnFabricAutonomousSystemFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bgp_neighbor.ip_bgp_neighbor import (
    IpBgpNeighborFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bgp_neighbor_activate_evpn.ip_bgp_neighbor_activate_evpn import (
    IpBgpNeighborActivateEvpnFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bgp_neighbor_admin_state.ip_bgp_neighbor_admin_state import (
    IpBgpNeighborAdminStateFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bgp_neighbor_bfd_state.ip_bgp_neighbor_bfd_state import (
    IpBgpNeighborBfdStateFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bgp_neighbor_ebgp_multihop.ip_bgp_neighbor_ebgp_multihop import (
    IpBgpNeighborEbgpMultihopFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bgp_neighbor_evpn_nbr_type_fabric.ip_bgp_neighbor_evpn_nbr_type_fabric import (
    IpBgpNeighborEvpnNbrTypeFabricFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bgp_neighbor_remote_as.ip_bgp_neighbor_remote_as import (
    IpBgpNeighborRemoteAsFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bgp_neighbor_route_reflector_client.ip_bgp_neighbor_route_reflector_client import (
    IpBgpNeighborRouteReflectorClientFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bgp_neighbor_ttl_security.ip_bgp_neighbor_ttl_security import (
    IpBgpNeighborTtlSecurityFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_bgp_neighbor_update_source.ip_bgp_neighbor_update_source import (
    IpBgpNeighborUpdateSourceFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_export.ip_export import (
    IpExportFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_import.ip_import import (
    IpImportFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_interface.ip_interface import (
    IpInterfaceFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_interface_anycast_gateway_address.ip_interface_anycast_gateway_address import (
    IpInterfaceAnycastGatewayAddressFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_interface_rtr_port.ip_interface_rtr_port import (
    IpInterfaceRtrPortFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_load_bgp.ip_load_bgp import (
    IpLoadBgpFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_load_ospf.ip_load_ospf import (
    IpLoadOspfFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_ospf_admin_state.ip_ospf_admin_state import (
    IpOspfAdminStateFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_ospf_area.ip_ospf_area import (
    IpOspfAreaFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_ospf_bfd_state.ip_ospf_bfd_state import (
    IpOspfBfdStateFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_ospf_interface.ip_ospf_interface import (
    IpOspfInterfaceFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_ospf_interface_admin_state.ip_ospf_interface_admin_state import (
    IpOspfInterfaceAdminStateFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_ospf_interface_area.ip_ospf_interface_area import (
    IpOspfInterfaceAreaFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_ospf_interface_bfd_state.ip_ospf_interface_bfd_state import (
    IpOspfInterfaceBfdStateFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_ospf_interface_type.ip_ospf_interface_type import (
    IpOspfInterfaceTypeFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_ospf_spf_timer.ip_ospf_spf_timer import (
    IpOspfSpfTimerFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_pim_interface.ip_pim_interface import (
    IpPimInterfaceFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_router_router_id.ip_router_router_id import (
    IpRouterRouterIdFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ip_static_route.ip_static_route import (
    IpStaticRouteFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.l2_interfaces.l2_interfaces import (
    L2_interfacesFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.l3_interfaces.l3_interfaces import (
    L3_interfacesFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.lacp_interfaces.lacp_interfaces import (
    LacpInterfacesFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.lag_interfaces.lag_interfaces import (
    LagInterfacesFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.linkagg_lacp_agg_actor_admin_key.linkagg_lacp_agg_actor_admin_key import (
    LinkaggLacpAggActorAdminKeyFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.linkagg_lacp_agg_actor_system_id.linkagg_lacp_agg_actor_system_id import (
    LinkaggLacpAggActorSystemIdFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.linkagg_lacp_agg_size.linkagg_lacp_agg_size import (
    LinkaggLacpAggSizeFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.linkagg_lacp_port_actor_admin_key.linkagg_lacp_port_actor_admin_key import (
    LinkaggLacpPortActorAdminKeyFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.linkagg_lacp_port_actor_system_id.linkagg_lacp_port_actor_system_id import (
    LinkaggLacpPortActorSystemIdFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.linkagg_static_agg_size.linkagg_static_agg_size import (
    LinkaggStaticAggSizeFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.linkagg_static_port_agg.linkagg_static_port_agg import (
    LinkaggStaticPortAggFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.lldp_global.lldp_global import (
    LldpGlobalFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.logging_global.logging_global import (
    LoggingGlobalFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ntp.ntp import (
    Ntp_Facts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ospf_interfaces.ospf_interfaces import (
    OspfInterfacesFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.ospfv2.ospfv2 import (
    OspfV2_Facts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.prefix_lists.prefix_lists import (
    PrefixListsFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.radius_servers.radius_servers import (
    Radius_serversFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.route_maps.route_maps import (
    RouteMapsFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service_access.service_access import (
    ServiceAccessFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service_bgp_evpn.service_bgp_evpn import (
    ServiceBgpEvpnFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service_bgp_evpn_node_type.service_bgp_evpn_node_type import (
    ServiceBgpEvpnNodeTypeFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service_bgp_evpn_route_target.service_bgp_evpn_route_target import (
    ServiceBgpEvpnRouteTargetFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service_bgp_evpn_site_id_pod_id.service_bgp_evpn_site_id_pod_id import (
    ServiceBgpEvpnSiteIdPodIdFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service_igmp_mld_proxy.service_igmp_mld_proxy import (
    ServiceIgmpMldProxyFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service_redist_source_vrf.service_redist_source_vrf import (
    ServiceRedistSourceVrfFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service_sap.service_sap import (
    ServiceSapFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service_spb.service_spb import (
    ServiceSpbFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service_vpls.service_vpls import (
    ServiceVplsFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service_vxlan.service_vxlan import (
    ServiceVxlanFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.spb_global.spb_global import (
    SpbGlobalFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.spb_interfaces.spb_interfaces import (
    SpbInterfacesFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.spb_ipvpn.spb_ipvpn import (
    SpbIpvpnFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.static_routes.static_routes import (
    Static_routesFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.switch_security.switch_security import (
    Switch_securityFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.trap_managers.trap_managers import (
    Trap_managersFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.vlan_members_tagged.vlan_members_tagged import (
    VlanMembersTaggedFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.vlans.vlans import (
    VlansFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.vrf.vrf import (
    VrfFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.vrf_address_family.vrf_address_family import (
    VrfAddressFamilyFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.vrrp_interfaces.vrrp_interfaces import (
    VrrpInterfacesFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.legacy.base import (
    Default,
)


FACT_LEGACY_SUBSETS = dict(default=Default)
FACT_RESOURCE_SUBSETS = dict(
    bfd_global=BfdGlobalFacts,
    bfd_interfaces=BfdInterfacesFacts,
    bgp=Bgp_Facts,
    bgp_address_family=BgpAddressFamilyFacts,
    bgp_global=BgpGlobalFacts,
    evpn_global=EvpnGlobalFacts,
    hostname=HostnameFacts,
    igmp_snooping=IgmpSnoopingFacts,
    interfaces=InterfacesFacts,
    ip_anycast_gateway_mac=IpAnycastGatewayMacFacts,
    ip_bfd_admin_state=IpBfdAdminStateFacts,
    ip_bfd_echo_interval=IpBfdEchoIntervalFacts,
    ip_bfd_interface=IpBfdInterfaceFacts,
    ip_bfd_interface_admin_state=IpBfdInterfaceAdminStateFacts,
    ip_bfd_receive=IpBfdReceiveFacts,
    ip_bfd_transmit=IpBfdTransmitFacts,
    ip_bgp_address_family_evpn=IpBgpAddressFamilyEvpnFacts,
    ip_bgp_admin_state=IpBgpAdminStateFacts,
    ip_bgp_autonomous_system=IpBgpAutonomousSystemFacts,
    ip_bgp_bfd_state=IpBgpBfdStateFacts,
    ip_bgp_client_to_client_reflection=IpBgpClientToClientReflectionFacts,
    ip_bgp_cluster_id=IpBgpClusterIdFacts,
    ip_bgp_evpn_fabric_autonomous_system=IpBgpEvpnFabricAutonomousSystemFacts,
    ip_bgp_neighbor=IpBgpNeighborFacts,
    ip_bgp_neighbor_activate_evpn=IpBgpNeighborActivateEvpnFacts,
    ip_bgp_neighbor_admin_state=IpBgpNeighborAdminStateFacts,
    ip_bgp_neighbor_bfd_state=IpBgpNeighborBfdStateFacts,
    ip_bgp_neighbor_ebgp_multihop=IpBgpNeighborEbgpMultihopFacts,
    ip_bgp_neighbor_evpn_nbr_type_fabric=IpBgpNeighborEvpnNbrTypeFabricFacts,
    ip_bgp_neighbor_remote_as=IpBgpNeighborRemoteAsFacts,
    ip_bgp_neighbor_route_reflector_client=IpBgpNeighborRouteReflectorClientFacts,
    ip_bgp_neighbor_ttl_security=IpBgpNeighborTtlSecurityFacts,
    ip_bgp_neighbor_update_source=IpBgpNeighborUpdateSourceFacts,
    ip_export=IpExportFacts,
    ip_import=IpImportFacts,
    ip_interface=IpInterfaceFacts,
    ip_interface_anycast_gateway_address=IpInterfaceAnycastGatewayAddressFacts,
    ip_interface_rtr_port=IpInterfaceRtrPortFacts,
    ip_load_bgp=IpLoadBgpFacts,
    ip_load_ospf=IpLoadOspfFacts,
    ip_ospf_admin_state=IpOspfAdminStateFacts,
    ip_ospf_area=IpOspfAreaFacts,
    ip_ospf_bfd_state=IpOspfBfdStateFacts,
    ip_ospf_interface=IpOspfInterfaceFacts,
    ip_ospf_interface_admin_state=IpOspfInterfaceAdminStateFacts,
    ip_ospf_interface_area=IpOspfInterfaceAreaFacts,
    ip_ospf_interface_bfd_state=IpOspfInterfaceBfdStateFacts,
    ip_ospf_interface_type=IpOspfInterfaceTypeFacts,
    ip_ospf_spf_timer=IpOspfSpfTimerFacts,
    ip_pim_interface=IpPimInterfaceFacts,
    ip_router_router_id=IpRouterRouterIdFacts,
    ip_static_route=IpStaticRouteFacts,
    l2_interfaces=L2_interfacesFacts,
    l3_interfaces=L3_interfacesFacts,
    lacp_interfaces=LacpInterfacesFacts,
    lag_interfaces=LagInterfacesFacts,
    linkagg_lacp_agg_actor_admin_key=LinkaggLacpAggActorAdminKeyFacts,
    linkagg_lacp_agg_actor_system_id=LinkaggLacpAggActorSystemIdFacts,
    linkagg_lacp_agg_size=LinkaggLacpAggSizeFacts,
    linkagg_lacp_port_actor_admin_key=LinkaggLacpPortActorAdminKeyFacts,
    linkagg_lacp_port_actor_system_id=LinkaggLacpPortActorSystemIdFacts,
    linkagg_static_agg_size=LinkaggStaticAggSizeFacts,
    linkagg_static_port_agg=LinkaggStaticPortAggFacts,
    lldp_global=LldpGlobalFacts,
    logging_global=LoggingGlobalFacts,
    ntp=Ntp_Facts,
    ospf_interfaces=OspfInterfacesFacts,
    ospfv2=OspfV2_Facts,
    prefix_lists=PrefixListsFacts,
    radius_servers=Radius_serversFacts,
    route_maps=RouteMapsFacts,
    service_access=ServiceAccessFacts,
    service_bgp_evpn=ServiceBgpEvpnFacts,
    service_bgp_evpn_node_type=ServiceBgpEvpnNodeTypeFacts,
    service_bgp_evpn_route_target=ServiceBgpEvpnRouteTargetFacts,
    service_bgp_evpn_site_id_pod_id=ServiceBgpEvpnSiteIdPodIdFacts,
    service_igmp_mld_proxy=ServiceIgmpMldProxyFacts,
    service_redist_source_vrf=ServiceRedistSourceVrfFacts,
    service_sap=ServiceSapFacts,
    service_spb=ServiceSpbFacts,
    service_vpls=ServiceVplsFacts,
    service_vxlan=ServiceVxlanFacts,
    spb_global=SpbGlobalFacts,
    spb_interfaces=SpbInterfacesFacts,
    spb_ipvpn=SpbIpvpnFacts,
    static_routes=Static_routesFacts,
    switch_security=Switch_securityFacts,
    trap_managers=Trap_managersFacts,
    vlan_members_tagged=VlanMembersTaggedFacts,
    vlans=VlansFacts,
    vrf=VrfFacts,
    vrf_address_family=VrfAddressFamilyFacts,
    vrrp_interfaces=VrrpInterfacesFacts,
)


class Facts(FactsBase):
    """The fact class for aos8"""

    VALID_LEGACY_GATHER_SUBSETS = frozenset(FACT_LEGACY_SUBSETS.keys())
    VALID_RESOURCE_SUBSETS = frozenset(FACT_RESOURCE_SUBSETS.keys())

    def __init__(self, module):
        super(Facts, self).__init__(module)

    def get_facts(self, legacy_facts_type=None, resource_facts_type=None, data=None):
        """Collect the facts for aos8

        :param legacy_facts_type: List of legacy facts types
        :param resource_facts_type: List of resource fact types
        :param data: previously collected conf
        :rtype: dict
        :return: the facts gathered
        """
        if self.VALID_RESOURCE_SUBSETS:
            self.get_network_resources_facts(FACT_RESOURCE_SUBSETS, resource_facts_type, data)

        if self.VALID_LEGACY_GATHER_SUBSETS:
            self.get_network_legacy_facts(FACT_LEGACY_SUBSETS, legacy_facts_type)

        return self.ansible_facts, self._warnings
