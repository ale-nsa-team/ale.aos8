# -*- coding: utf-8 -*-
# Copyright (c) Alcatel-Lucent Enterprise
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
Describes the options of an object of AOS, for its config class and its facts class
"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type


class Option(object):
    """One option of a module and its keyword in AOS.

    default is the value that AOS does not show. An option without a default value has a
    removal command: "no <object> <keyword>", unless remove gives another form.
    A flag is a keyword without a value. AOS has it by default when shown_off is set, and
    then shows only that it is removed.
    """

    def __init__(
        self,
        name,
        keyword,
        default=None,
        flag=False,
        words=None,
        quoted=False,
        remove=None,
        kind=str,
        shown_off=False,
    ):
        self.name = name
        self.keyword = keyword
        self.default = shown_off if flag else default
        self.flag = flag
        # words of AOS for the values True and False
        self.words = words
        if words:
            self.default = False
        self.quoted = quoted
        self.remove = remove or "no {line} {keyword}"
        self.kind = kind

    def value(self, item):
        value = (item or {}).get(self.name)
        return self.default if value is None else value

    def read(self, text, entry):
        """Add the option to the entry when this text of the configuration sets it."""
        if text != self.keyword and not text.startswith(self.keyword + " "):
            return
        value = text.replace(self.keyword, "", 1).strip().strip('"')
        if self.flag:
            entry[self.name] = True
        elif self.words:
            entry[self.name] = value == self.words[0]
        elif value:
            entry[self.name] = self.kind(value)

    def command(self, line, value):
        """The command that gives this value to the option of the object."""
        if self.flag and value:
            return "%s %s" % (line, self.keyword)
        if value is None or self.flag:
            prefix, _space, rest = line.rpartition(" ip ")
            if prefix:
                # the keyword no comes after the VRF
                return prefix + " " + self.remove.format(line="ip " + rest, keyword=self.keyword)
            return self.remove.format(line=line, keyword=self.keyword)
        if self.words:
            value = self.words[0] if value else self.words[1]
        return "%s %s %s" % (line, self.keyword, '"%s"' % value if self.quoted else value)


def option_commands(options, line, want, have):
    """The commands that change an object. What is removed goes first, in the opposite order."""
    removed, changed = [], []
    for option in options:
        new, old = option.value(want), option.value(have)
        if new == old:
            continue
        if new == option.default:
            removed.insert(0, option.command(line, new))
        else:
            changed.append(option.command(line, new))
    return removed + changed
