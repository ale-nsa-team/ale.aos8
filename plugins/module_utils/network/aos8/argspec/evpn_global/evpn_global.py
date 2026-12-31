# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_evpn_global module
"""


class EvpnGlobalArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_evpn_global module"""

    argument_spec = {
        "config": {
            "type": "dict",
            "options": {
                "node_type": {
                    "type": "str",
                    "choices": ["leaf", "border-leaf", "spine", "border-spine", "super-spine"],
                },
                "site_id": {"type": "str"},
                "pod_id": {"type": "int"},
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
