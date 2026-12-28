.. _ale.aos8.aos8_ip_ospf_interface_bfd_state_module:

ale.aos8.aos8_ip_ospf_interface_bfd_state
*****************************************

**Resource module to configure the BFD state of OSPF interfaces**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the BFD state of OSPF interfaces on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
   * - – ``bfd_state``
     - str
     - ``enable``, ``disable``
     - Enables or disables BFD on the OSPF interface. It is needed, except with ``state=deleted``.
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
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` makes the whole resource match the task. The interfaces that are not in the task go back to ``disable``, in every VRF. ``deleted`` puts the given interfaces back to ``disable``. Without ``config``, this is done for every interface, in every VRF. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_ospf_interfaces``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The OSPF interface must exist. ``ale.aos8.aos8_ip_ospf_interface`` creates it.
- AOS removes this setting from its configuration when it has its default value, so ``deleted`` sets the default value. It is ``disable``.

Examples
--------

.. code-block:: yaml

    - name: Set the BFD state of two interfaces
      ale.aos8.aos8_ip_ospf_interface_bfd_state:
        config:
          - interface_name: val 31
            bfd_state: enable
          - interface_name: red33
            bfd_state: enable
            vrf_name: RED
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip ospf interface "val 31" bfd-state enable
    # vrf RED ip ospf interface "red33" bfd-state enable

    - name: Read the BFD state from the switch
      ale.aos8.aos8_ip_ospf_interface_bfd_state:
        state: gathered

    - name: Set it back to the default value, replaced state
      ale.aos8.aos8_ip_ospf_interface_bfd_state:
        config:
          - interface_name: val 31
            bfd_state: disable
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # ip ospf interface "val 31" bfd-state disable

    - name: Set one interface and put every other one back to the default value
      ale.aos8.aos8_ip_ospf_interface_bfd_state:
        config:
          - interface_name: val 31
            bfd_state: enable
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # ip ospf interface "val32" bfd-state disable
    # vrf RED ip ospf interface "red33" bfd-state disable
    # ip ospf interface "val 31" bfd-state enable

    - name: Put one interface back to the default value
      ale.aos8.aos8_ip_ospf_interface_bfd_state:
        config:
          - interface_name: val 31
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # ip ospf interface "val 31" bfd-state disable

    - name: Put every interface back to the default value
      ale.aos8.aos8_ip_ospf_interface_bfd_state:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # ip ospf interface "val32" bfd-state disable
    # vrf RED ip ospf interface "red33" bfd-state disable

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_ip_ospf_interface_bfd_state:
        config:
          - interface_name: users
            bfd_state: enable
            vrf_name: BLUE
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf BLUE ip ospf interface "users" bfd-state enable

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_ospf_interface_bfd_state:
        running_config: |
          ip ospf interface "users"
          ip ospf interface "users" bfd-state enable
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - interface_name: users
    #   bfd_state: enable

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip ospf interface \"val 31\" bfd-state enable", "vrf RED ip ospf interface \"red33\" bfd-state enable"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"bfd_state": "enable", "interface_name": "users"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf BLUE ip ospf interface \"users\" bfd-state enable"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
