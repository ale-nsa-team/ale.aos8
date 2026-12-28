.. _ale.aos8.aos8_ip_static_route_module:

ale.aos8.aos8_ip_static_route
*****************************

**Resource module to configure IPv4 static routes**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the IPv4 static routes of Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.
- A route is identified by its VRF, its destination and its next hop. Several routes can have the same destination.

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
     - A list of static routes.
   * - – ``default``
     - bool
     -
     - Says that the entry is in the default VRF, which is the case when ``config[].vrf_name`` is left out.
   * - – ``destination``
     - str / **required**
     -
     - Destination of the route, as in ``10.0.0.0/24`` or ``10.0.0.0 255.255.255.0``. An address alone is a host route.
   * - – ``follows``
     - str
     -
     - IPv4 address whose route is followed to reach the destination (recursive route).
   * - – ``gateway``
     - str
     -
     - IPv4 address of the next hop.
   * - – ``interface``
     - str
     -
     - Name of the IP interface used as next hop.
   * - – ``metric``
     - int
     -
     - Metric of the route. The switch uses 1 when it is left out.
   * - – ``name``
     - str
     -
     - Name of the route.
   * - – ``null_route``
     - bool
     - Default: ``false``
     - Drops the traffic to the destination.
   * - – ``tag``
     - int
     -
     - Tag of the route.
   * - – ``vrf_name``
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
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes the routes to each given destination match the task exactly. Other routes to the same destination are removed. ``overridden`` makes the whole resource match the task. Static routes found on the switch that are not in the task are removed, in every VRF. ``deleted`` removes the given routes, or every route to a destination given alone. Without ``config``, every IPv4 static route is removed, in every VRF. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- Each route needs one next hop, given by ``config[].gateway``, ``config[].null_route``, ``config[].interface`` or ``config[].follows``. The ``deleted`` state also accepts a destination alone.
- ``ale.aos8.aos8_static_routes`` manages the same routes. Use only one of the two modules for a given route.

Examples
--------

.. code-block:: yaml

    - name: Create static routes with each type of next hop
      ale.aos8.aos8_ip_static_route:
        config:
          - destination: 10.80.1.0/24
            gateway: 10.10.10.254
          - destination: 10.80.2.0/24
            gateway: 10.10.10.254
            metric: 5
            tag: 10
            name: Site two
          - destination: 10.80.3.0/24
            null_route: true
          - destination: 10.80.4.0/24
            interface: int_10
          - destination: 10.80.5.0/24
            follows: 10.90.0.1
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip static-route 10.80.1.0/24 gateway 10.10.10.254 metric 1
    # ip static-route 10.80.2.0/24 gateway 10.10.10.254 metric 5 tag 10 name "Site two"
    # ip static-route 10.80.3.0/24 gateway null metric 1
    # ip static-route 10.80.4.0/24 interface int_10 metric 1
    # ip static-route 10.80.5.0/24 follows 10.90.0.1 metric 1

    - name: Create a static route in a VRF
      ale.aos8.aos8_ip_static_route:
        config:
          - destination: 10.81.0.0/24
            vrf_name: RED
            gateway: 10.10.31.254
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip static-route 10.81.0.0/24 gateway 10.10.31.254 metric 1

    - name: Change the metric and the name of a route
      ale.aos8.aos8_ip_static_route:
        config:
          - destination: 10.80.2.0/24
            gateway: 10.10.10.254
            metric: 7
            name: Site 2
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip static-route 10.80.2.0/24 gateway 10.10.10.254 metric 7 tag 10 name "Site 2"

    - name: Replace the routes to a destination (the other next hop, the tag and the name are removed)
      ale.aos8.aos8_ip_static_route:
        config:
          - destination: 10.80.1.0/24
            gateway: 10.10.10.254
          - destination: 10.80.2.0/24
            gateway: 10.10.10.254
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # no ip static-route 10.80.1.0/24 gateway 10.10.10.253
    # no ip static-route 10.80.2.0/24 gateway 10.10.10.254
    # ip static-route 10.80.2.0/24 gateway 10.10.10.254 metric 1

    - name: Read the static routes from the switch
      ale.aos8.aos8_ip_static_route:
        state: gathered

    - name: Keep only two routes (every other IPv4 static route is removed)
      ale.aos8.aos8_ip_static_route:
        config:
          - destination: 10.80.1.0/24
            gateway: 10.10.10.254
          - destination: 10.80.3.0/24
            null_route: true
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip static-route 10.80.4.0/24 interface int_10
    # vrf RED no ip static-route 10.81.0.0/24 gateway 10.10.31.254

    - name: Show the command for a route without connecting to the switch
      ale.aos8.aos8_ip_static_route:
        config:
          - destination: 0.0.0.0/0
            gateway: 192.168.1.1
            name: Default
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip static-route 0.0.0.0/0 gateway 192.168.1.1 metric 1 name "Default"

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_static_route:
        running_config: |
          ip static-route 10.51.0.0/24 gateway 10.20.0.9 metric 1 tag 10 name "R One"
          ip static-route 10.52.0.0/24 gateway 0.0.0.0 metric 1
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - destination: 10.51.0.0/24
    #   null_route: false
    #   gateway: 10.20.0.9
    #   name: R One
    #   metric: 1
    #   tag: 10
    # - destination: 10.52.0.0/24
    #   null_route: true
    #   metric: 1

    - name: Remove every route to a destination
      ale.aos8.aos8_ip_static_route:
        config:
          - destination: 10.80.3.0/24
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip static-route 10.80.3.0/24 gateway null

    - name: Remove every IPv4 static route
      ale.aos8.aos8_ip_static_route:
        state: deleted

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip static-route 10.80.1.0/24 gateway 10.10.10.254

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip static-route 10.80.1.0/24 gateway 10.10.10.254 metric 1", "ip static-route 10.80.2.0/24 gateway 10.10.10.254 metric 5 tag 10 name \"Site two\"", "ip static-route 10.80.3.0/24 gateway null metric 1", "ip static-route 10.80.4.0/24 interface int_10 metric 1", "ip static-route 10.80.5.0/24 follows 10.90.0.1 metric 1"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"destination": "10.51.0.0/24", "gateway": "10.20.0.9", "metric": 1, "name": "R One", "null_route": false, "tag": 10}, {"destination": "10.52.0.0/24", "metric": 1, "null_route": true}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["ip static-route 0.0.0.0/0 gateway 192.168.1.1 metric 1 name \"Default\""]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
