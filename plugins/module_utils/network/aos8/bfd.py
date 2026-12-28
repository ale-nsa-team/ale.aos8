# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
"""
The options of BFD
"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type


from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.options import Option

COMMAND = "show configuration snapshot bfd"

GLOBAL = (
    Option("transmit", "transmit", default=300, kind=int),
    Option("receive", "receive", default=300, kind=int),
    Option("multiplier", "multiplier", default=3, kind=int),
    Option("echo_interval", "echo-interval", default=300, kind=int),
    Option("admin_state", "admin-state", default="disable"),
)
# the default timers of an interface are the ones of the switch
INTERFACE = (
    Option("transmit", "transmit", kind=int),
    Option("receive", "receive", kind=int),
    Option("multiplier", "multiplier", kind=int),
    Option("echo_interval", "echo-interval", kind=int),
    Option("admin_state", "admin-state", default="disable"),
)
