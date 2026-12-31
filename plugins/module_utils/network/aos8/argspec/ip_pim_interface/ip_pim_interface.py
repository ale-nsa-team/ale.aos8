# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_ip_pim_interface module
"""


class IpPimInterfaceArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_ip_pim_interface module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "vrf_name": {"type": "str"},
                "default": {"type": "bool"},
                "if_name": {"type": "str", "required": True},
                "stub": {"type": "bool"},
                "hello_interval": {"type": "int"},
                "triggered_hello": {"type": "int"},
                "joinprune_interval": {"type": "int"},
                "hello_holdtime": {"type": "int"},
                "joinprune_holdtime": {"type": "int"},
                "prune_delay": {"type": "int"},
                "override_interval": {"type": "int"},
                "dr_priority": {"type": "int"},
                "prune_limit_interval": {"type": "int"},
                "graft_retry_interval": {"type": "int"},
                "df_election_robustness": {"type": "int"},
                "joinprune_mtu": {"type": "int"},
                "joinprune_delay": {"type": "int"},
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
