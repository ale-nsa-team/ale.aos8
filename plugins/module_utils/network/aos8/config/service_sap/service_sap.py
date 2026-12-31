# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_service_sap config class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.service import (
    Aos8ServiceBase,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service import COMMAND
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.service_access.service_access import (
    ServiceAccessFacts,
)


class ServiceSap(Aos8ServiceBase):
    """The aos8_service_sap config class"""

    RESOURCE = "service_sap"

    def flatten(self, config):
        items = []
        for entry in super(ServiceSap, self).flatten(config):
            port, group = entry.pop("port", None), entry.pop("linkagg", None)
            if bool(port) == bool(group):
                self._module.fail_json(
                    msg="service %s needs either port or linkagg" % entry["service_id"]
                )
            sap = str(entry.pop("sap_id", "0")).lstrip(":")
            for place in self._places(port, group):
                items.append(dict(entry, sap="%s:%s" % (place, sap)))
        return items

    @staticmethod
    def _places(port, group):
        if group:
            last = group.get("agg_id2") or group["agg_id"]
            return ["linkagg %d" % number for number in range(group["agg_id"], last + 1)]
        match = re.match(r"(.*/)(\d+)-(\d+)$", port)
        if not match:
            return ["port " + port]
        numbers = range(int(match.group(2)), int(match.group(3)) + 1)
        return ["port %s%d" % (match.group(1), number) for number in numbers]

    def build_commands(self, state, want, have):
        commands = super(ServiceSap, self).build_commands(state, want, have)
        if self.state not in ("deleted", "rendered"):
            self.check_ethernet_segments(want)
        return commands

    def check_ethernet_segments(self, want):
        """Warns about the access ports of EVPN services that are not Ethernet segments.

        AOS accepts the configuration, but may not announce the service to the other switches.
        """
        data = self._connection.get(COMMAND) or ""
        reader = ServiceAccessFacts.__new__(ServiceAccessFacts)
        evpn = reader.evpn_services(data)
        missing = set()
        for entry in reader.parse(data):
            if entry.get("evpn_ethernet_segment") != "enable":
                kind = "port" if entry.get("port") else "linkagg"
                missing.add("%s %s" % (kind, entry.get("port") or entry["agg_id"]))
        found = []
        for item in want:
            place = item["sap"].partition(":")[0]
            if item["service_id"] in evpn and place in missing and place not in found:
                found.append(place)
        if found:
            self._module.warn(
                "These access ports of EVPN services are not Ethernet segments: %s. "
                "The switch may not announce the services to the other switches. "
                "Set vlan_xlation and evpn_ethernet_segment to enable with aos8_service_access."
                % ", ".join(found),
            )

    def item_key(self, item):
        return (item["service_id"], item["sap"])

    def item_scope(self, item):
        return self.item_key(item)

    def comparable(self, item):
        trust = item.get("trusted", "trusted")
        if trust == "un-trusted":
            trust += " %s" % item.get("priority", 0)
        mss = item.get("tcp_mss") or {}
        if mss.get("overlay_profile"):
            mss = "overlay-profile %s" % mss["overlay_profile"]
        else:
            mss = mss.get("num")
        return dict(
            description=item.get("description"),
            mss=mss,
            trust=trust,
            stats=item.get("stats", "disable"),
            admin=item.get("admin_state", "enable"),
        )

    def set_commands(self, want, have):
        new, old = self.comparable(want), self.comparable(have or {})
        start = " sap %s" % want["sap"]
        commands = [
            self.command(want, "%s %s" % (start, keyword), remove=True)
            for name, keyword in (("description", "description"), ("mss", "tcp-mss"))
            if old[name] is not None and new[name] is None
        ]
        text = ""
        for name, form in (
            ("description", ' description "%s"'),
            ("mss", " tcp-mss %s"),
            ("trust", " %s"),
            ("stats", " stats %s"),
            ("admin", " admin-state %s"),
        ):
            if new[name] is not None and new[name] != old[name]:
                text += form % new[name]
        if text or not have:
            commands.append(self.command(want, start + text))
        return commands

    def delete_commands(self, have):
        return [self.command(have, " sap %s" % have["sap"], remove=True)]
