# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_ospf_interface_admin_state config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8AttributeBase,
)


class IpOspfInterfaceAdminState(Aos8AttributeBase):
    """The aos8_ip_ospf_interface_admin_state config class"""

    RESOURCE = "ip_ospf_interface_admin_state"
    COMMAND = "ospf interface"
    ATTRIBUTE = "admin_state"
    DEFAULT = "disable"
