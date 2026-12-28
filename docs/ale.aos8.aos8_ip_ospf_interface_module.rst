.. _ale.aos8.aos8_ip_ospf_interface_module:

ale.aos8.aos8_ip_ospf_interface
*******************************

**Resource module to configure OSPF interfaces**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module adds IP interfaces to OSPF and removes them on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of OSPF interfaces.
   * - – ``default``
     - bool
     -
     - Says that the entry is in the default VRF, which is the case when ``config[].vrf_name`` is left out.
   * - – ``interface_name``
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
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot ospf`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` makes the whole resource match the task. OSPF interfaces found on the switch that are not in the task are removed from OSPF, in every VRF. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_ospf_interfaces``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- OSPF must be loaded in the VRF, and the IP interface must have an address.
- Removing an interface from OSPF removes its area, type and other OSPF settings. The IP interface stays.
- The settings of an OSPF interface are managed with ``ale.aos8.aos8_ip_ospf_interface_area``, ``ale.aos8.aos8_ip_ospf_interface_type``, ``ale.aos8.aos8_ip_ospf_interface_admin_state`` and ``ale.aos8.aos8_ip_ospf_interface_bfd_state``.

Examples
--------

.. code-block:: yaml

    - name: Add interfaces to OSPF, in the default VRF and in another one
      ale.aos8.aos8_ip_ospf_interface:
        config:
          - interface_name: val 31
          - interface_name: red33
            vrf_name: RED
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip ospf interface "val 31"
    # vrf RED ip ospf interface "red33"

    - name: Give an interface already in OSPF, replaced state
      ale.aos8.aos8_ip_ospf_interface:
        config:
          - interface_name: val32
        state: replaced

    # No command is sent: the switch already matches the task

    - name: Read the OSPF interfaces from the switch
      ale.aos8.aos8_ip_ospf_interface:
        state: gathered

    - name: Keep only one interface (every other OSPF interface is removed)
      ale.aos8.aos8_ip_ospf_interface:
        config:
          - interface_name: val32
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip ospf interface "val 31"
    # vrf RED no ip ospf interface "red33"

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_ip_ospf_interface:
        config:
          - interface_name: users
            vrf_name: BLUE
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf BLUE ip ospf interface "users"

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_ospf_interface:
        running_config: |
          ip ospf interface "users"
          ip ospf interface "users" area 0.0.0.0
          vrf RED ip ospf interface "red33"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - interface_name: users
    # - interface_name: red33
    #   vrf_name: RED

    - name: Remove an interface that has OSPF settings
      ale.aos8.aos8_ip_ospf_interface:
        config:
          - interface_name: val32
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip ospf interface "val32"

    - name: Remove every interface from OSPF
      ale.aos8.aos8_ip_ospf_interface:
        state: deleted

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip ospf interface "val 31"
    # vrf RED no ip ospf interface "red33"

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip ospf interface \"val 31\"", "vrf RED ip ospf interface \"red33\""]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"interface_name": "users"}, {"interface_name": "red33", "vrf_name": "RED"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf BLUE ip ospf interface \"users\""]``

Authors
-------

- AOS8 Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
