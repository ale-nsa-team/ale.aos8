.. _ale.aos8.aos8_ip_interface_anycast_gateway_address_module:

ale.aos8.aos8_ip_interface_anycast_gateway_address
**************************************************

**Resource module to configure the anycast gateway address of IP interfaces**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the anycast gateway address of the IP interfaces that are bound to a service, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of IP interfaces.
   * - – ``anycast_gateway_address``
     - str
     -
     - The anycast gateway address. It is needed, except with ``state=deleted``.
   * - – ``default``
     - bool
     -
     - Says that the entry is in the default VRF, which is the case when ``config[].vrf_name`` is left out.
   * - – ``if_name``
     - str / **required**
     -
     - Name of the IP interface. It is case sensitive and can contain spaces.
   * - – ``vrf_name``
     - str
     -
     - Name of the VRF. The default VRF is used when it is left out.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot ip`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` makes the whole resource match the task. The address is removed from the interfaces that are not in the task, in every VRF. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_l3_interfaces``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The interface must exist. ``ale.aos8.aos8_ip_interface`` creates it.
- The VRF needs a MAC address for its anycast gateways. ``ale.aos8.aos8_ip_anycast_gateway_mac`` sets it.

Examples
--------

.. code-block:: yaml

    - name: Set the anycast gateway address of two IP interfaces
      ale.aos8.aos8_ip_interface_anycast_gateway_address:
        config:
          - if_name: irb1300
            anycast_gateway_address: 10.130.0.254
            vrf_name: RED
          - if_name: irb1301
            anycast_gateway_address: 10.131.0.254
            vrf_name: RED
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip interface "irb1300" anycast-gateway-address 10.130.0.254
    # vrf RED ip interface "irb1301" anycast-gateway-address 10.131.0.254

    - name: Change one address and keep the other one
      ale.aos8.aos8_ip_interface_anycast_gateway_address:
        config:
          - if_name: irb1300
            anycast_gateway_address: 10.130.0.254
            vrf_name: RED
          - if_name: irb1301
            anycast_gateway_address: 10.131.0.253
            vrf_name: RED
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip interface "irb1301" anycast-gateway-address 10.131.0.253

    - name: Read the anycast gateway addresses from the switch
      ale.aos8.aos8_ip_interface_anycast_gateway_address:
        state: gathered

    - name: Change the address of an interface, replaced state
      ale.aos8.aos8_ip_interface_anycast_gateway_address:
        config:
          - if_name: irb1300
            anycast_gateway_address: 10.130.0.253
            vrf_name: RED
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip interface "irb1300" anycast-gateway-address 10.130.0.253

    - name: Keep the address of one interface only (every other one is removed)
      ale.aos8.aos8_ip_interface_anycast_gateway_address:
        config:
          - if_name: irb1300
            anycast_gateway_address: 10.130.0.253
            vrf_name: RED
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # vrf RED no ip interface "irb1301" anycast-gateway-address

    - name: Show the command without connecting to the switch
      ale.aos8.aos8_ip_interface_anycast_gateway_address:
        config:
          - if_name: irb 9
            anycast_gateway_address: 10.9.0.254
            vrf_name: GREEN
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf GREEN ip interface "irb 9" anycast-gateway-address 10.9.0.254

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_interface_anycast_gateway_address:
        running_config: |
          vrf RED ip interface "irb100" address 10.100.0.1 mask 255.255.255.0 service 100 anycast-gateway-address 10.100.0.254 ifindex 2
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - if_name: irb100
    #   anycast_gateway_address: 10.100.0.254
    #   vrf_name: RED

    - name: Remove the address of an interface
      ale.aos8.aos8_ip_interface_anycast_gateway_address:
        config:
          - if_name: irb1300
            vrf_name: RED
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED no ip interface "irb1300" anycast-gateway-address

    - name: Remove every anycast gateway address
      ale.aos8.aos8_ip_interface_anycast_gateway_address:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED no ip interface "irb1302" anycast-gateway-address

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["vrf RED ip interface \"irb1300\" anycast-gateway-address 10.130.0.254", "vrf RED ip interface \"irb1301\" anycast-gateway-address 10.131.0.254"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"anycast_gateway_address": "10.100.0.254", "if_name": "irb100", "vrf_name": "RED"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf GREEN ip interface \"irb 9\" anycast-gateway-address 10.9.0.254"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
