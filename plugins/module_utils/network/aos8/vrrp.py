# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
"""
The options of the virtual routers of VRRP
"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type


COMMAND = "show configuration snapshot vrrp"
INTERFACES = 'show configuration snapshot | grep "ip interface"'
VRFS = "show configuration snapshot chassis"
# the options of a virtual router and their default values, in the order of the commands
DEFAULTS = (
    ("version", 2),
    ("interval", 100),
    ("priority", 100),
    ("preempt", True),
    ("accept", True),
)


def option_text(name, value):
    """The words of AOS that give this value to the option."""
    if name == "version":
        return "version v%s" % value
    if isinstance(value, bool):
        return name if value else "no " + name
    return "%s %s" % (name, value)
