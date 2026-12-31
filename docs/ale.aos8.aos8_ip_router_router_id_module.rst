.. _ale.aos8.aos8_ip_router_router_id_module:

ale.aos8.aos8_ip_router_router_id
*********************************

**Resource module to configure the router ID**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module sets the router ID of the default VRF on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - dict
     -
     - The router ID.
   * - – ``router_id``
     - str
     -
     - Router ID, written as an IPv4 address. It is needed, except with ``state=deleted``.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot ip-routing`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` does the same as ``merged``. ``deleted`` sets the router ID back to the primary address of the switch. ``config`` is not needed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- Without a router ID in its configuration, the switch uses its primary address, which ``show ip router-id`` gives. AOS has no command to remove the router ID, so ``deleted`` sets it to this address.

Examples
--------

.. code-block:: yaml

    - name: Set the router ID
      ale.aos8.aos8_ip_router_router_id:
        config:
          router_id: 10.255.1.1
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip router router-id 10.255.1.1

    - name: Replace the router ID
      ale.aos8.aos8_ip_router_router_id:
        config:
          router_id: 10.255.1.2
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # ip router router-id 10.255.1.2

    - name: Read the router ID from the switch
      ale.aos8.aos8_ip_router_router_id:
        state: gathered

    - name: Override the router ID
      ale.aos8.aos8_ip_router_router_id:
        config:
          router_id: 10.255.1.4
        state: overridden

    # Commands sent to the switch
    # ---------------------------
    # ip router router-id 10.255.1.4

    - name: Put the router ID back to the address that the switch uses by default
      ale.aos8.aos8_ip_router_router_id:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # ip router router-id 10.255.9.9

    - name: Show the command for a router ID without connecting to the switch
      ale.aos8.aos8_ip_router_router_id:
        config:
          router_id: 1.1.1.1
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip router router-id 1.1.1.1

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_router_router_id:
        running_config: |
          ip router router-id 1.1.1.10
          vrf RED ip router router-id 2.2.2.10
        state: parsed

    # Value returned as parsed
    # ------------------------
    # router_id: 1.1.1.10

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
     - dict
     - when the module changed the switch
     - The configuration found on the switch after the module ran.
   * - ``before``
     - dict
     - when ``state`` is ``merged`` or ``replaced`` or ``overridden`` or ``deleted``
     - The configuration found on the switch before the module ran.
   * - ``commands``
     - list
     - when ``state`` is ``merged`` or ``replaced`` or ``overridden`` or ``deleted``
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip router router-id 10.255.1.1"]``
   * - ``gathered``
     - dict
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - dict
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``{"router_id": "1.1.1.10"}``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["ip router router-id 1.1.1.1"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
