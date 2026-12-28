# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
What the facts classes of the service modules share
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type


import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase


COMMAND = "show configuration snapshot svcmgr"


def vnid(value):
    """The number of a VXLAN network identifier, also when it is dotted: 0.4.176 -> 1200"""
    number = 0
    for part in str(value).split("."):
        number = number * 256 + int(part)
    return number


def words(text, names):
    """The value of each option of a line, and its description.

    names gives the option of the module for each keyword of AOS.
    """
    found = {}
    match = re.search(r' description "([^"]*)"', text)
    if match:
        found["description"] = match.group(1)
        text = text.replace(match.group(0), "")
    for keyword, name in names.items():
        match = re.search(r"(?:^|\s)%s (\S+)" % keyword, text)
        if match:
            found[name] = match.group(1)
    return found


class Aos8ServiceFactsBase(Aos8FactsBase):
    """Reads the configuration of the services, in every VRF."""

    COMMAND = COMMAND

    def lines(self, pattern, data):
        """The service lines that match. The service is a number, the rest of the line is text."""
        found = self.matches(r"service (?P<service_id>\d+) " + pattern, data)
        return [dict(entry, service_id=int(entry["service_id"])) for entry in found]

    def evpn_services(self, data):
        """The VXLAN services with BGP EVPN, by number."""
        pattern = r"vxlan vnid \S+ (?P<text>.*bgp-evpn enable.*)"
        return dict((entry["service_id"], entry) for entry in self.lines(pattern, data))
