# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8 lag_interfaces fact class
"""

import re

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.argspec.lag_interfaces.lag_interfaces import (
    LagInterfacesArgs,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.base import Aos8FactsBase
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.linkagg_lacp_agg_size.linkagg_lacp_agg_size import (
    LinkaggLacpAggSizeFacts,
)
from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.facts.linkagg_static_agg_size.linkagg_static_agg_size import (
    LinkaggStaticAggSizeFacts,
)


class LagInterfacesFacts(Aos8FactsBase):
    """Reads the link aggregates and their ports"""

    RESOURCE = "lag_interfaces"
    ARGSPEC = LagInterfacesArgs
    COMMAND = "show configuration snapshot linkagg"
    PORT = r"(?m)^linkagg %s port (\S+) %s (\d+)\s*$"

    def parse(self, data):
        result = []
        for kind, reader, keyword, option in (
            ("static", LinkaggStaticAggSizeFacts, "agg", "agg_id"),
            ("lacp", LinkaggLacpAggSizeFacts, "actor admin-key", "actor_admin_key"),
        ):
            ports = re.findall(self.PORT % (kind, keyword), data)
            for item in reader(self._module).parse(data):
                members = [port for port, number in ports if int(number) == item.get(option)]
                result.append(dict(item, type=kind, members=[{"member": port} for port in members]))
        return result
