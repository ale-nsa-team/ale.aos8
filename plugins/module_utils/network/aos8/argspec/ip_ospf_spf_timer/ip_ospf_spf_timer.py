# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_ip_ospf_spf_timer module
"""


class IpOspfSpfTimerArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_ip_ospf_spf_timer module"""

    argument_spec = {
        "config": {
            "type": "dict",
            "options": {
                "delay": {"type": "int"},
                "hold": {"type": "int"},
                "vrf_name": {"type": "str"},
                "default": {"type": "bool"},
            },
        },
        "running_config": {"type": "str"},
        "state": {
            "type": "str",
            "choices": [
                "merged",
                "replaced",
                "overridden",
                "deleted",
                "gathered",
                "rendered",
                "parsed",
            ],
            "default": "merged",
        },
    }
