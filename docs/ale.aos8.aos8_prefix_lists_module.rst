.. _ale.aos8.aos8_prefix_lists_module:

ale.aos8.aos8_prefix_lists
**************************

**Resource module to configure the prefix lists used to select routes**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the lists of prefixes that select routes, ``ip access-list`` and ``ipv6 access-list`` in AOS, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8. They are not lists that filter traffic.
- A route map uses a prefix list to select the routes to redistribute, to import or to export.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 22 14 20 44

   * - Parameter
     - Type
     - Choices / default
     - Comments
   * - ``config``
     - list / elements=dict
     -
     - A list of prefix lists, for each VRF and address family.
   * - – ``afi``
     - str / **required**
     - ``ipv4``, ``ipv6``
     - Address family.
   * - – ``prefix_lists``
     - list / elements=dict
     -
     - The prefix lists.
   * - – – ``entries``
     - list / elements=dict
     -
     - The prefixes of the list.
   * - – – – ``action``
     - str
     - ``permit``, ``deny``
     - What a route that matches gets. A new entry has ``permit`` when it is left out.
   * - – – – ``aggregate``
     - bool
     -
     - Announces the prefix as one route when there is a route for it or for one of its subnets. It needs ``config[].prefix_lists[].entries[].action=permit`` and cannot be used with ``config[].prefix_lists[].entries[].le``.
   * - – – – ``le``
     - int
     -
     - Highest prefix length that matches. AOS knows only ``32`` for IPv4 and ``128`` for IPv6, which select the prefix and all its subnets. When it is left out, a new entry selects this exact route.
   * - – – – ``prefix``
     - str / **required**
     -
     - Address and prefix length, as in ``10.1.0.0/16``.
   * - – – ``name``
     - str / **required**
     -
     - Name of the prefix list, 20 characters at most.
   * - – ``vrf``
     - str
     -
     - Name of the VRF. The default VRF is used when it is left out.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot ip-routing`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given prefix lists and prefixes. The other prefixes of a list stay. ``replaced`` makes each given prefix list match the task exactly. Its other prefixes are removed. ``overridden`` does the same, and removes the prefix lists that are not in the task, in every VRF. ``deleted`` removes the given prefix lists. Without ``config[].prefix_lists``, every prefix list of this VRF and address family is removed. Without ``config``, every prefix list is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- An IPv4 and an IPv6 prefix list of the same VRF cannot have the same name.
- Create the VRF first, then the prefix lists, the route maps, and what uses the route maps. Remove them in the opposite order.
- AOS uses the longest prefix that matches a route. The entries of a prefix list have no order, so they have no sequence number.
- Without a keyword, AOS takes all the subnets of a prefix. This module always gives the keyword: a prefix alone is this exact route, as for the other vendors.
- New entries are added before the other ones are removed.
- AOS refuses to remove a prefix list that a route map uses.

Examples
--------

.. code-block:: yaml

    - name: Create prefix lists in two VRFs
      ale.aos8.aos8_prefix_lists:
        config:
          - afi: ipv4
            prefix_lists:
              - name: DC-SUBNETS
                entries:
                  - prefix: 10.100.120.0/24
                  - prefix: 10.100.130.0/24
                    action: permit
              - name: CAMPUS
                entries:
                  - prefix: 172.16.0.0/12
                    action: permit
                    le: 32
          - vrf: RED
            afi: ipv4
            prefix_lists:
              - name: DC-SUBNETS
                entries:
                  - prefix: 10.0.0.0/8
                    aggregate: true
                  - prefix: 10.9.0.0/16
                    action: deny
                    le: 32
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip access-list "DC-SUBNETS"
    # ip access-list "CAMPUS"
    # vrf RED ip access-list "DC-SUBNETS"
    # ip access-list "DC-SUBNETS" address 10.100.120.0/24 action permit redist-control no-subnets
    # ip access-list "DC-SUBNETS" address 10.100.130.0/24 action permit redist-control no-subnets
    # ip access-list "CAMPUS" address 172.16.0.0/12 action permit redist-control all-subnets
    # vrf RED ip access-list "DC-SUBNETS" address 10.0.0.0/8 action permit redist-control aggregate
    # vrf RED ip access-list "DC-SUBNETS" address 10.9.0.0/16 action deny redist-control all-subnets

    - name: Add an IPv6 prefix list
      ale.aos8.aos8_prefix_lists:
        config:
          - afi: ipv6
            prefix_lists:
              - name: DC-V6
                entries:
                  - prefix: 2001:db8:120::/48
                  - prefix: 2001:DB8:9::/48
                    le: 128
                    action: deny
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ipv6 access-list "DC-V6"
    # ipv6 access-list "DC-V6" address 2001:db8:120::/48 action permit redist-control no-subnets
    # ipv6 access-list "DC-V6" address 2001:db8:9::/48 action deny redist-control all-subnets

    - name: Change the action of a prefix (its subnets stay selected)
      ale.aos8.aos8_prefix_lists:
        config:
          - afi: ipv4
            prefix_lists:
              - name: CAMPUS
                entries:
                  - prefix: 172.16.0.0/12
                    action: deny
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip access-list "CAMPUS" address 172.16.0.0/12 action deny redist-control all-subnets

    - name: Select only the exact route
      ale.aos8.aos8_prefix_lists:
        config:
          - afi: ipv4
            prefix_lists:
              - name: CAMPUS
                entries:
                  - prefix: 172.16.0.0/12
                    aggregate: false
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip access-list "CAMPUS" address 172.16.0.0/12 action deny redist-control no-subnets

    - name: Read the prefix lists from the switch
      ale.aos8.aos8_prefix_lists:
        state: gathered

    - name: Make a prefix list match the task exactly
      ale.aos8.aos8_prefix_lists:
        config:
          - afi: ipv4
            prefix_lists:
              - name: DC-SUBNETS
                entries:
                  - prefix: 10.100.120.0/24
                  - prefix: 10.100.140.0/24
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # ip access-list "DC-SUBNETS" address 10.100.140.0/24 action permit redist-control no-subnets
    # no ip access-list "DC-SUBNETS" address 10.100.130.0/24

    - name: Keep only this prefix list, in every VRF
      ale.aos8.aos8_prefix_lists:
        config:
          - vrf: RED
            afi: ipv4
            prefix_lists:
              - name: DC-SUBNETS
                entries:
                  - prefix: 10.0.0.0/8
                    le: 32
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # vrf RED ip access-list "DC-SUBNETS" address 10.0.0.0/8 action permit redist-control all-subnets
    # vrf RED no ip access-list "DC-SUBNETS" address 10.9.0.0/16
    # no ip access-list "DC-SUBNETS"
    # no ip access-list "CAMPUS"
    # no ipv6 access-list "DC-V6"

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_prefix_lists:
        config:
          - vrf: default
            afi: ipv4
            prefix_lists:
              - name: DEFAULT
                entries:
                  - prefix: 0.0.0.0/0
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip access-list "DEFAULT"
    # - ip access-list "DEFAULT" address 0.0.0.0/0 action permit redist-control no-subnets

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_prefix_lists:
        running_config: |
          vrf RED ip access-list "A"
          vrf RED ip access-list "A" address 10.1.0.0/16 action deny redist-control all-subnets
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - vrf: RED
    #   afi: ipv4
    #   prefix_lists:
    #     - name: A
    #       entries:
    #         - prefix: 10.1.0.0/16
    #           action: deny
    #           le: 32

    - name: Remove a prefix list
      ale.aos8.aos8_prefix_lists:
        config:
          - afi: ipv4
            prefix_lists:
              - name: CAMPUS
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip access-list "CAMPUS"

    - name: Remove every prefix list
      ale.aos8.aos8_prefix_lists:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED no ip access-list "DC-SUBNETS"

Return values
-------------

.. list-table::
   :header-rows: 1
   :widths: 22 14 20 44

   * - Key
     - Type
     - Returned
     - Description
   * - ``after``
     - list
     - when the module changed the switch
     - The configuration found on the switch after the module ran.
   * - ``before``
     - list
     - when ``state`` is ``merged`` or ``replaced`` or ``overridden`` or ``deleted``
     - The configuration found on the switch before the module ran.
   * - ``commands``
     - list
     - when ``state`` is ``merged`` or ``replaced`` or ``overridden`` or ``deleted``
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip access-list \"DC-SUBNETS\"", "ip access-list \"CAMPUS\"", "vrf RED ip access-list \"DC-SUBNETS\"", "ip access-list \"DC-SUBNETS\" address 10.100.120.0/24 action permit redist-control no-subnets", "ip access-list \"DC-SUBNETS\" address 10.100.130.0/24 action permit redist-control no-subnets", "ip access-list \"CAMPUS\" address 172.16.0.0/12 action permit redist-control all-subnets", "vrf RED ip access-list \"DC-SUBNETS\" address 10.0.0.0/8 action permit redist-control aggregate", "vrf RED ip access-list \"DC-SUBNETS\" address 10.9.0.0/16 action deny redist-control all-subnets"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"afi": "ipv4", "prefix_lists": [{"entries": [{"action": "deny", "le": 32, "prefix": "10.1.0.0/16"}], "name": "A"}], "vrf": "RED"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["ip access-list \"DEFAULT\"", "ip access-list \"DEFAULT\" address 0.0.0.0/0 action permit redist-control no-subnets"]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
