# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The arg spec for the aos8_linkagg_lacp_agg_actor_admin_key module
"""


class LinkaggLacpAggActorAdminKeyArgs(object):  # pylint: disable=R0903
    """The arg spec for the aos8_linkagg_lacp_agg_actor_admin_key module"""

    argument_spec = {
        "config": {
            "type": "list",
            "elements": "dict",
            "options": {
                "agg_id": {"type": "int", "required": True},
                "agg_id_range_end": {"type": "int"},
                "actor_admin_key": {"type": "int", "no_log": False},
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
