.. _ale.aos8.aos8_ip_bfd_interface_module:

ale.aos8.aos8_ip_bfd_interface
******************************

**Resource module to configure BFD interfaces**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module adds IP interfaces to BFD and removes them on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of BFD interfaces.
   * - – ``default``
     - bool
     -
     - Says that the entry is in the default VRF, which is the case when ``config[].vrf_name`` is left out.
   * - – ``if_name``
     - str / **required**
     -
     - Name of the IP interface. It is case sensitive and can contain spaces.
   * - – ``ip_version``
     - str
     - ``ip`` (default), ``ipv6``
     - Says if it is an IPv4 or an IPv6 interface.
   * - – ``vrf_name``
     - str
     -
     - Name of the VRF. The default VRF is used when it is left out.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot bfd`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` makes the whole resource match the task. BFD interfaces found on the switch that are not in the task are removed from BFD, in every VRF. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_bfd_interfaces``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The IP interface must exist.
- A new BFD interface is disabled. ``ale.aos8.aos8_ip_bfd_interface_admin_state`` enables it.
- Removing an interface from BFD removes its BFD settings. The IP interface stays.

Examples
--------

.. code-block:: yaml

    - name: Add interfaces to BFD, IPv4, IPv6 and in a VRF
      ale.aos8.aos8_ip_bfd_interface:
        config:
          - if_name: val 31
            ip_version: ip
          - if_name: val v6
            ip_version: ipv6
          - if_name: red33
            ip_version: ip
            vrf_name: RED
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bfd interface "val 31"
    # ipv6 bfd interface "val v6"
    # vrf RED ip bfd interface "red33"

    - name: Give an interface already in BFD, replaced state
      ale.aos8.aos8_ip_bfd_interface:
        config:
          - if_name: val32
            ip_version: ip
        state: replaced

    # No command is sent: the switch already matches the task

    - name: Read the BFD interfaces from the switch
      ale.aos8.aos8_ip_bfd_interface:
        state: gathered

    - name: Keep only one interface (every other BFD interface is removed)
      ale.aos8.aos8_ip_bfd_interface:
        config:
          - if_name: val32
            ip_version: ip
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip bfd interface "val 31"
    # no ipv6 bfd interface "val v6"
    # vrf RED no ip bfd interface "red33"

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_ip_bfd_interface:
        config:
          - if_name: users
            ip_version: ip
            vrf_name: BLUE
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf BLUE ip bfd interface "users"

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_bfd_interface:
        running_config: "ip bfd interface \"users\" \nip bfd interface \"users\" admin-state enable\nvrf\
          \ RED ipv6 bfd interface \"red6\" \n"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - if_name: users
    #   ip_version: ip
    # - if_name: red6
    #   ip_version: ipv6
    #   vrf_name: RED

    - name: Remove an enabled interface from BFD
      ale.aos8.aos8_ip_bfd_interface:
        config:
          - if_name: val32
            ip_version: ip
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip bfd interface "val32"

    - name: Remove every interface from BFD
      ale.aos8.aos8_ip_bfd_interface:
        state: deleted

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip bfd interface "val 31"
    # vrf RED no ip bfd interface "red33"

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip bfd interface \"val 31\"", "ipv6 bfd interface \"val v6\"", "vrf RED ip bfd interface \"red33\""]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"if_name": "users", "ip_version": "ip"}, {"if_name": "red6", "ip_version": "ipv6", "vrf_name": "RED"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf BLUE ip bfd interface \"users\""]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
