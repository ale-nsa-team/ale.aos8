# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 bfd_interfaces fact class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.bfd_interfaces.bfd_interfaces import (
    BfdInterfacesArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.bfd import (
    COMMAND,
    INTERFACE,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.objects import (
    Aos8ObjectFactsBase,
)


class BfdInterfacesFacts(Aos8ObjectFactsBase):
    """Reads the BFD interfaces of every VRF"""

    RESOURCE = "bfd_interfaces"
    ARGSPEC = BfdInterfacesArgs
    COMMAND = COMMAND
    LINE = "ip bfd interface"
    OPTIONS = INTERFACE
