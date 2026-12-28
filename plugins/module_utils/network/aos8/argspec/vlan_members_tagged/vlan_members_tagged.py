# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_vlan_members_tagged module
"""


class VlanMembersTaggedArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_vlan_members_tagged module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "vlan_id": {"type": "int", "required": True},
                "vlan_id_range_end": {"type": "int"},
                "member_type": {"type": "str", "required": True, "choices": ["port", "linkagg"]},
                "port": {"type": "str"},
                "port_range_end": {"type": "str"},
                "agg_id": {"type": "int"},
                "agg_id_range_end": {"type": "int"},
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
