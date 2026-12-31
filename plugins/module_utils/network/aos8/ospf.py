# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
"""
The options of OSPF
"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type


from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.options import Option

COMMAND = "show configuration snapshot ospf"
STATE = ("enable", "disable")

INTERFACE = (
    Option("area_id", "area"),
    Option("network", "type", default="broadcast"),
    Option("cost", "cost", default=1, kind=int),
    Option("priority", "priority", default=1, kind=int),
    Option("hello_interval", "hello-interval", kind=int),
    Option("dead_interval", "dead-interval", kind=int),
    Option("retransmit_interval", "retrans-interval", default=5, kind=int),
    Option("transmit_delay", "transit-delay", default=1, kind=int),
    Option("bfd", "bfd-state", words=STATE),
    Option("admin_state", "admin-state", default="disable"),
)
