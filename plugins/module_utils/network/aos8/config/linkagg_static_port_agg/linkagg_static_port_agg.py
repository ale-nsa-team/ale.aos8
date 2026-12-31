# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_linkagg_static_port_agg config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.linkagg import (
    Aos8LinkaggAttributeBase,
)


class LinkaggStaticPortAgg(Aos8LinkaggAttributeBase):
    """The aos8_linkagg_static_port_agg config class"""

    RESOURCE = "linkagg_static_port_agg"
    KIND = "static port"
    ID = "port"
    ATTRIBUTES = (("agg_id", "agg"),)

    def set_commands(self, want, have):
        # AOS refuses a port that is already in a link aggregate
        removal = self.delete_commands(have) if have else []
        return removal + super(LinkaggStaticPortAgg, self).set_commands(want, None)

    def delete_commands(self, have):
        return [self.line(have, remove=True)]
