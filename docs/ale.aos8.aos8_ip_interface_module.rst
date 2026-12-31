.. _ale.aos8.aos8_ip_interface_module:

ale.aos8.aos8_ip_interface
**************************

**Resource module to configure IP interfaces**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the IP interfaces of Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8, in the default VRF and in the other VRF instances.
- An interface is bound to a VLAN or to a service. ``Loopback0`` is bound to neither.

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
   * - – ``address``
     - str
     -
     - IPv4 address of the interface. A prefix length can be added, as in ``10.0.0.1/24``, in place of ``config[].mask``.
   * - – ``admin_state``
     - str
     - ``enable``, ``disable``
     - Administrative state of the interface. A new interface is created enabled.
   * - – ``chassis_id``
     - str
     -
     - Chassis of the management interface. Required with ``config[].interface_type=local_chassis``.
   * - – ``default``
     - bool
     -
     - Says that the interface is in the default VRF, which is the case when ``config[].vrf_name`` is left out.
   * - – ``encapsulation``
     - str
     - ``eth2``, ``snap``
     - Encapsulation of the interface. The default is ``eth2``.
   * - – ``forward``
     - bool
     -
     - Forwards IP packets to other subnets. The switch does it by default.
   * - – ``if_name``
     - str / **required**
     -
     - Name of the interface. It is case sensitive and can contain spaces.
   * - – ``ifindex``
     - int
     -
     - Index of the interface. This value is read from the switch and returned by the module. It is ignored when given in a task.
   * - – ``interface_type``
     - str
     - ``standard`` (default), ``emp``, ``master_emp``, ``local_chassis``
     - Type of the interface. ``emp``, ``master_emp`` and ``local_chassis`` are the management interfaces of the switch.
   * - – ``local_proxy_arp``
     - bool
     -
     - Enables local proxy ARP. It is disabled by default.
   * - – ``mapped_cvlan``
     - int
     -
     - Customer VLAN mapped to the VLAN of the interface. Only some OmniSwitch models support it.
   * - – ``mask``
     - str
     -
     - Subnet mask of the interface.
   * - – ``primary``
     - bool
     -
     - Makes the interface the primary one of its VLAN.
   * - – ``service``
     - int
     -
     - Service of the interface. Mutually exclusive with ``config[].vlan``.
   * - – ``vip_address``
     - str
     -
     - Virtual IP address of the interface. Mutually exclusive with ``config[].address``.
   * - – ``vlan``
     - int
     -
     - VLAN of the interface. Mutually exclusive with ``config[].service``.
   * - – ``vrf_name``
     - str
     -
     - Name of the VRF of the interface. The default VRF is used when it is left out.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot ip`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given entry match the task exactly. Attributes that are left out go back to their default value. ``overridden`` makes the whole resource match the task. Interfaces found on the switch that are not in the task are removed, in every VRF, except the management interfaces. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- AOS cannot change the address of ``Loopback0``. The module removes the interface and creates it again.
- The management interfaces (``config[].interface_type=emp``, ``config[].interface_type=master_emp`` and ``config[].interface_type=local_chassis``) are never removed by this module.
- When AOS refuses the address of a new interface, it keeps the interface without an address.
- ``config[].vip_address``, ``config[].mapped_cvlan`` and the management interfaces could not be tested on a virtual switch.
- An interface name is unique on the switch, whatever the VRF.

Examples
--------

.. code-block:: yaml

    - name: Create Loopback0, an interface on a VLAN and an interface in a VRF
      ale.aos8.aos8_ip_interface:
        config:
          - if_name: Loopback0
            address: 10.255.0.1
          - if_name: if30
            address: 10.10.30.1
            mask: 255.255.255.0
            vlan: 30
          - if_name: if31
            vrf_name: RED
            address: 10.10.31.1
            mask: 255.255.255.0
            vlan: 31
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip interface "Loopback0" address 10.255.0.1
    # ip interface "if30" address 10.10.30.1 mask 255.255.255.0 vlan 30
    # vrf RED ip interface "if31" address 10.10.31.1 mask 255.255.255.0 vlan 31

    - name: Change the address of an interface
      ale.aos8.aos8_ip_interface:
        config:
          - if_name: if30
            address: 10.10.30.2
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip interface "if30" address 10.10.30.2 mask 255.255.255.0

    - name: Change every option of an interface
      ale.aos8.aos8_ip_interface:
        config:
          - if_name: if30
            admin_state: disable
            forward: false
            local_proxy_arp: true
            encapsulation: snap
            primary: true
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip interface "if30" admin-state disable no forward local-proxy-arp primary snap

    - name: Replace an interface (the options go back to their default value)
      ale.aos8.aos8_ip_interface:
        config:
          - if_name: if30
            address: 10.10.30.2
            mask: 255.255.255.0
            vlan: 30
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # ip interface "if30" admin-state enable forward no local-proxy-arp no primary eth2

    - name: Change the address of Loopback0
      ale.aos8.aos8_ip_interface:
        config:
          - if_name: Loopback0
            address: 10.255.0.2
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # no ip interface "Loopback0"
    # ip interface "Loopback0" address 10.255.0.2

    - name: Read the IP interfaces from the switch
      ale.aos8.aos8_ip_interface:
        state: gathered

    - name: Keep only int_10, if30 and Loopback0 (every other interface is removed)
      ale.aos8.aos8_ip_interface:
        config:
          - if_name: int_10
            address: 10.10.10.1
            mask: 255.255.255.0
            vlan: 10
          - if_name: if30
            address: 10.10.30.2
            mask: 255.255.255.0
            vlan: 30
          - if_name: Loopback0
            address: 10.255.0.2
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # vrf RED no ip interface "if31"

    - name: Create an interface on a service
      ale.aos8.aos8_ip_interface:
        config:
          - if_name: irb100
            address: 10.10.100.1
            mask: 255.255.255.0
            service: 100
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip interface "irb100" address 10.10.100.1 mask 255.255.255.0 service 100

    - name: Show the commands for the management interfaces without connecting to the switch
      ale.aos8.aos8_ip_interface:
        config:
          - if_name: emp
            interface_type: emp
            address: 192.168.1.10
            mask: 255.255.255.0
          - if_name: master emp
            interface_type: master_emp
            address: 192.168.1.11
            mask: 255.255.255.0
          - if_name: local
            interface_type: local_chassis
            chassis_id: '1'
            address: 192.168.1.12
            mask: 255.255.255.0
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip interface emp address 192.168.1.10 mask 255.255.255.0
    # - ip interface master emp address 192.168.1.11 mask 255.255.255.0
    # - ip interface local chassis-id 1 address 192.168.1.12 mask 255.255.255.0

    - name: Show the commands for the options of some models without connecting to the switch
      ale.aos8.aos8_ip_interface:
        config:
          - if_name: vip50
            vip_address: 10.50.0.1
            mask: 255.255.255.0
            vlan: 50
          - if_name: if51
            address: 10.51.0.1
            mask: 255.255.255.0
            vlan: 51
            mapped_cvlan: 100
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip interface "vip50" vip-address 10.50.0.1 mask 255.255.255.0 vlan 50
    # - ip interface "if51" address 10.51.0.1 mask 255.255.255.0 vlan 51 mapped-cvlan 100

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_interface:
        running_config: |
          ip interface "Loopback0" address 1.1.1.10
          ip interface "users" address 10.20.0.1 mask 255.255.255.0 admin-state disable vlan 20 no forward ifindex 1
          vrf RED ip interface "red22" address 10.22.0.1 mask 255.255.255.0 vlan 22 ifindex 2
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - interface_type: standard
    #   if_name: Loopback0
    #   address: 1.1.1.10
    # - interface_type: standard
    #   if_name: users
    #   address: 10.20.0.1
    #   mask: 255.255.255.0
    #   admin_state: disable
    #   vlan: 20
    #   ifindex: 1
    #   forward: false
    # - interface_type: standard
    #   if_name: red22
    #   vrf_name: RED
    #   address: 10.22.0.1
    #   mask: 255.255.255.0
    #   vlan: 22
    #   ifindex: 2

    - name: Remove an interface
      ale.aos8.aos8_ip_interface:
        config:
          - if_name: if30
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip interface "if30"

    - name: Remove every IP interface except the management interfaces
      ale.aos8.aos8_ip_interface:
        state: deleted

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip interface "Loopback0"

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip interface \"Loopback0\" address 10.255.0.1", "ip interface \"if30\" address 10.10.30.1 mask 255.255.255.0 vlan 30", "vrf RED ip interface \"if31\" address 10.10.31.1 mask 255.255.255.0 vlan 31"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"address": "1.1.1.10", "if_name": "Loopback0", "interface_type": "standard"}, {"address": "10.20.0.1", "admin_state": "disable", "forward": false, "if_name": "users", "ifindex": 1, "interface_type": "standard", "mask": "255.255.255.0", "vlan": 20}, {"address": "10.22.0.1", "if_name": "red22", "ifindex": 2, "interface_type": "standard", "mask": "255.255.255.0", "vlan": 22, "vrf_name": "RED"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["ip interface emp address 192.168.1.10 mask 255.255.255.0", "ip interface master emp address 192.168.1.11 mask 255.255.255.0", "ip interface local chassis-id 1 address 192.168.1.12 mask 255.255.255.0"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
