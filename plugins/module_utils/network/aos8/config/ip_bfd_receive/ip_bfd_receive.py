# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The aos8_ip_bfd_receive config class
"""

from ansible_collections.ale.aos8.plugins.module_utils.network.aos8.config.base import (
    Aos8SettingBase,
)


class IpBfdReceive(Aos8SettingBase):
    """The aos8_ip_bfd_receive config class"""

    RESOURCE = "ip_bfd_receive"
    COMMAND = "ip bfd"
    SETTINGS = (("receive_interval", "receive"),)
    REPLACE_DEFAULTS = {"receive_interval": 300}
