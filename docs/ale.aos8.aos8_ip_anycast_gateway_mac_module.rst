.. _ale.aos8.aos8_ip_anycast_gateway_mac_module:

ale.aos8.aos8_ip_anycast_gateway_mac
************************************

**Resource module to configure the MAC address of the anycast gateways**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the MAC address that the anycast gateways of a VRF use, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of addresses, one for each VRF at most.
   * - – ``default``
     - bool
     -
     - Says that the entry is in the default VRF, which is the case when ``config[].vrf_name`` is left out.
   * - – ``mac_address``
     - str
     -
     - The MAC address, when ``config[].mac_type=manual``.
   * - – ``mac_type``
     - str
     - ``auto``, ``manual``
     - ``auto`` lets AOS choose the address, and ``manual`` uses ``config[].mac_address``. When it is left out, it is ``manual`` if ``config[].mac_address`` is given. One of the two is needed, except with ``state=deleted``.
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
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` makes the whole resource match the task. The address is removed from the VRFs that are not in the task. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The switches of a fabric must use the same address for a VRF.
- AOS refuses to remove the address while an IP interface of the VRF has an anycast gateway address. ``ale.aos8.aos8_ip_interface_anycast_gateway_address`` removes them.

Examples
--------

.. code-block:: yaml

    - name: Set the address of the anycast gateways in two VRFs
      ale.aos8.aos8_ip_anycast_gateway_mac:
        config:
          - vrf_name: RED
            mac_type: auto
          - vrf_name: BLUE
            mac_type: manual
            mac_address: 00:00:5e:00:01:02
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip anycast-gateway-mac auto
    # vrf BLUE ip anycast-gateway-mac 00:00:5e:00:01:02

    - name: Give an existing address and a new one in the same list
      ale.aos8.aos8_ip_anycast_gateway_mac:
        config:
          - vrf_name: RED
            mac_type: auto
          - default: true
            mac_type: auto
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip anycast-gateway-mac auto

    - name: Read the addresses from the switch
      ale.aos8.aos8_ip_anycast_gateway_mac:
        state: gathered

    - name: Change the address of a VRF
      ale.aos8.aos8_ip_anycast_gateway_mac:
        config:
          - vrf_name: RED
            mac_type: manual
            mac_address: 00:00:5e:00:01:03
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip anycast-gateway-mac 00:00:5e:00:01:03

    - name: Keep the address of one VRF only (every other one is removed)
      ale.aos8.aos8_ip_anycast_gateway_mac:
        config:
          - vrf_name: RED
            mac_type: auto
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip anycast-gateway-mac
    # vrf BLUE no ip anycast-gateway-mac
    # vrf RED ip anycast-gateway-mac auto

    - name: Show the command without connecting to the switch
      ale.aos8.aos8_ip_anycast_gateway_mac:
        config:
          - vrf_name: GREEN
            mac_type: auto
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf GREEN ip anycast-gateway-mac auto

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_anycast_gateway_mac:
        running_config: |
          vrf RED ip anycast-gateway-mac auto
          vrf BLUE ip anycast-gateway-mac 00:00:5e:00:01:02
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - vrf_name: RED
    #   mac_type: auto
    # - vrf_name: BLUE
    #   mac_type: manual
    #   mac_address: 00:00:5e:00:01:02

    - name: Remove the address of a VRF
      ale.aos8.aos8_ip_anycast_gateway_mac:
        config:
          - vrf_name: RED
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED no ip anycast-gateway-mac

    - name: Remove every address
      ale.aos8.aos8_ip_anycast_gateway_mac:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf BLUE no ip anycast-gateway-mac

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["vrf RED ip anycast-gateway-mac auto", "vrf BLUE ip anycast-gateway-mac 00:00:5e:00:01:02"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"mac_type": "auto", "vrf_name": "RED"}, {"mac_address": "00:00:5e:00:01:02", "mac_type": "manual", "vrf_name": "BLUE"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf GREEN ip anycast-gateway-mac auto"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
