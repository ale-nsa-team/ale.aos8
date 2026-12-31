# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 ospf_interfaces fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.ospf_interfaces.ospf_interfaces import (
    OspfInterfacesArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.objects import (
    Aos8ObjectFactsBase,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.ospf import (
    COMMAND,
    INTERFACE,
)


class OspfInterfacesFacts(Aos8ObjectFactsBase):
    """Reads the OSPF interfaces of every VRF"""

    RESOURCE = "ospf_interfaces"
    ARGSPEC = OspfInterfacesArgs
    COMMAND = COMMAND
    LINE = "ip ospf interface"
    OPTIONS = INTERFACE
