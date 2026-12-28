# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_service_igmp_mld_proxy module
"""


class ServiceIgmpMldProxyArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_service_igmp_mld_proxy module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "vrf_name": {"type": "str"},
                "default": {"type": "bool"},
                "service_id": {"type": "int", "required": True},
                "igmp_mld_proxy": {"type": "str", "choices": ["enable", "disable"]},
                "igmp_proxy": {"type": "str", "choices": ["enable", "disable"]},
                "mld_proxy": {"type": "str", "choices": ["enable", "disable"]},
                "smet_capability": {"type": "str", "choices": ["enable", "disable"]},
                "smet_on_multihome": {"type": "str", "choices": ["df", "all"]},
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
