.. _ale.aos8.aos8_vrrp_interfaces_module:

ale.aos8.aos8_vrrp_interfaces
*****************************

**Resource module to configure the VRRP virtual routers of IP interfaces**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the IPv4 virtual routers of VRRP on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8. Each entry is an IP interface, with its virtual routers.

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
     - A list of IP interfaces with their virtual routers.
   * - – ``name``
     - str / **required**
     -
     - Name of the IP interface. It is case sensitive and can contain spaces.
   * - – ``virtual_routers``
     - list / elements=dict
     -
     - The virtual routers of the interface. With ``state=deleted``, only the given virtual routers are removed. Every virtual router of the interface is removed when the list is left out.
   * - – – ``accept``
     - bool
     -
     - Lets the master answer to packets for the virtual address when it does not have this address on its own interface, as a ping. It exists with version 3 only. The default value is ``true``.
   * - – – ``addresses``
     - list / elements=str
     -
     - Virtual IPv4 addresses, without a mask. A virtual router needs one address before it is enabled. With ``state=merged``, the addresses are added to the ones of the switch.
   * - – – ``admin_state``
     - str
     - ``enable``, ``disable``
     - Administrative state of the virtual router. The default value is ``disable``.
   * - – – ``interval``
     - int
     -
     - Time between two advertisements, in hundredths of a second. The default value is 100. With version 2, it is a multiple of 100, from 100 to 25500. With version 3, it is a multiple of 10, from 10 to 4090. It goes back to 100 when the version changes and the interval is left out.
   * - – – ``preempt``
     - bool
     -
     - Lets a switch with a higher priority take the place of the master. The default value is ``true``.
   * - – – ``priority``
     - int
     -
     - Priority to become the master, from 1 to 255. The highest one wins. The default value is 100. 255 is only for the switch that has the virtual address on its own interface. AOS gives it 255 when the virtual router is enabled, whatever the task says.
   * - – – ``version``
     - int
     - ``2``, ``3``
     - Version of VRRP. It must be the same on every switch of the virtual router. The default value is 2.
   * - – – ``vrid``
     - int / **required**
     -
     - Identifier of the virtual router, from 1 to 255. It can only be on one interface of a VRF.
   * - – ``vrf``
     - str
     -
     - Name of the VRF. The default VRF is used when it is left out.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot vrrp`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given interface match the task exactly. Virtual routers and addresses that are not in the task are removed, and options that are left out go back to their default value, except ``config[].virtual_routers[].admin_state``, which does not change. ``overridden`` does the same, and removes the virtual routers from the interfaces that are not in the task, in every VRF. ``deleted`` removes the given virtual routers, or every virtual router of an interface that is given alone. Without ``config``, every IPv4 virtual router is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- AOS changes a virtual router only while it is disabled. The module disables it, makes the change and enables it again. Another switch can become the master during the change.
- The IP interface must exist, see ``ale.aos8.aos8_l3_interfaces``. AOS removes the virtual routers of an interface that is removed.
- AOS loads VRRP in the default VRF, and in the VRFs created with the ``max`` profile. The module loads it in the VRFs with the ``low`` profile, and refuses the ones created with ``ale.aos8.aos8_vrf#module:config[].no_autoload_vrrp=true``.
- IPv6 virtual routers, VRRP groups, tracking policies and the default values of the switch are not managed.

Examples
--------

.. code-block:: yaml

    - name: Join the gateway of the users as a backup, and create the one of another VRF
      ale.aos8.aos8_vrrp_interfaces:
        config:
          - name: val 31
            virtual_routers:
              - vrid: 11
                addresses:
                  - 10.31.0.254
                priority: 90
                version: 2
                admin_state: enable
          - name: red33
            vrf: RED
            virtual_routers:
              - vrid: 21
                addresses:
                  - 10.33.0.254
                version: 3
                interval: 50
                accept: true
                admin_state: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip vrrp 11 interface "val 31"
    # ip vrrp 11 interface "val 31" version v2
    # ip vrrp 11 interface "val 31" priority 90
    # ip vrrp 11 interface "val 31" address 10.31.0.254
    # ip vrrp 11 interface "val 31" admin-state enable
    # vrf RED ip vrrp 21 interface "red33"
    # vrf RED ip vrrp 21 interface "red33" version v3
    # vrf RED ip vrrp 21 interface "red33" interval 50 accept
    # vrf RED ip vrrp 21 interface "red33" address 10.33.0.254
    # vrf RED ip vrrp 21 interface "red33" admin-state enable

    - name: Take over the gateway (the virtual router is disabled during the change)
      ale.aos8.aos8_vrrp_interfaces:
        config:
          - name: val 31
            virtual_routers:
              - vrid: 11
                priority: 140
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip vrrp 11 interface "val 31" admin-state disable
    # ip vrrp 11 interface "val 31" priority 140
    # ip vrrp 11 interface "val 31" admin-state enable

    - name: Add a virtual address, and another virtual router with version 3
      ale.aos8.aos8_vrrp_interfaces:
        config:
          - name: val 31
            virtual_routers:
              - vrid: 11
                addresses:
                  - 10.31.0.253
              - vrid: 12
                addresses:
                  - 10.31.0.252
                version: 3
                interval: 10
                preempt: false
                accept: false
                admin_state: disable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip vrrp 11 interface "val 31" admin-state disable
    # ip vrrp 11 interface "val 31" address 10.31.0.253
    # ip vrrp 11 interface "val 31" admin-state enable
    # ip vrrp 12 interface "val 31"
    # ip vrrp 12 interface "val 31" version v3
    # ip vrrp 12 interface "val 31" interval 10 no preempt no accept
    # ip vrrp 12 interface "val 31" address 10.31.0.252

    - name: Read the virtual routers from the switch
      ale.aos8.aos8_vrrp_interfaces:
        state: gathered

    - name: Change the version (the interval goes back to its default value)
      ale.aos8.aos8_vrrp_interfaces:
        config:
          - name: val 31
            virtual_routers:
              - vrid: 12
                version: 2
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip vrrp 12 interface "val 31" version v2
    # ip vrrp 12 interface "val 31" interval 100

    - name: Make an interface match the task exactly (the other virtual router and the other address are
        removed)
      ale.aos8.aos8_vrrp_interfaces:
        config:
          - name: val 31
            virtual_routers:
              - vrid: 11
                addresses:
                  - 10.31.0.253
                interval: 200
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # no ip vrrp 12 interface "val 31"
    # ip vrrp 11 interface "val 31" admin-state disable
    # ip vrrp 11 interface "val 31" interval 200 priority 100
    # ip vrrp 11 interface "val 31" no address 10.31.0.254
    # ip vrrp 11 interface "val 31" admin-state enable

    - name: Keep only one virtual router (every other one is removed, in every VRF)
      ale.aos8.aos8_vrrp_interfaces:
        config:
          - name: val 31
            virtual_routers:
              - vrid: 11
                addresses:
                  - 10.31.0.254
                priority: 110
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip vrrp 13 interface "val32"
    # vrf RED no ip vrrp 21 interface "red33"
    # vrf LOWV no ip vrrp 31 interface "low34"
    # ip vrrp 11 interface "val 31" interval 100 priority 110
    # ip vrrp 11 interface "val 31" no address 10.31.0.253

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_vrrp_interfaces:
        config:
          - name: users
            vrf: BLUE
            virtual_routers:
              - vrid: 5
                addresses:
                  - 10.5.0.1
                version: 3
                interval: 50
                accept: true
                admin_state: enable
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf BLUE ip vrrp 5 interface "users"
    # - vrf BLUE ip vrrp 5 interface "users" version v3
    # - vrf BLUE ip vrrp 5 interface "users" interval 50 accept
    # - vrf BLUE ip vrrp 5 interface "users" address 10.5.0.1
    # - vrf BLUE ip vrrp 5 interface "users" admin-state enable

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_vrrp_interfaces:
        running_config: |
          ip vrrp 11 interface "t20" priority 90 preempt interval 100 version v2
          ip vrrp 11 interface "t20" address 10.20.0.1
          ip vrrp 11 interface "t20" admin-state enable
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - name: t20
    #   virtual_routers:
    #     - vrid: 11
    #       addresses:
    #         - 10.20.0.1
    #       priority: 90
    #       version: 2
    #       interval: 100
    #       preempt: true
    #       admin_state: enable

    - name: Remove one virtual router
      ale.aos8.aos8_vrrp_interfaces:
        config:
          - name: val 31
            virtual_routers:
              - vrid: 12
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip vrrp 12 interface "val 31"

    - name: Remove every virtual router of an interface
      ale.aos8.aos8_vrrp_interfaces:
        config:
          - name: val 31
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip vrrp 11 interface "val 31"

    - name: Remove every virtual router of the switch
      ale.aos8.aos8_vrrp_interfaces:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip vrrp 13 interface "val32"
    # vrf RED no ip vrrp 21 interface "red33"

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip vrrp 11 interface \"val 31\"", "ip vrrp 11 interface \"val 31\" version v2", "ip vrrp 11 interface \"val 31\" priority 90", "ip vrrp 11 interface \"val 31\" address 10.31.0.254", "ip vrrp 11 interface \"val 31\" admin-state enable", "vrf RED ip vrrp 21 interface \"red33\"", "vrf RED ip vrrp 21 interface \"red33\" version v3", "vrf RED ip vrrp 21 interface \"red33\" interval 50 accept", "vrf RED ip vrrp 21 interface \"red33\" address 10.33.0.254", "vrf RED ip vrrp 21 interface \"red33\" admin-state enable"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"name": "t20", "virtual_routers": [{"addresses": ["10.20.0.1"], "admin_state": "enable", "interval": 100, "preempt": true, "priority": 90, "version": 2, "vrid": 11}]}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf BLUE ip vrrp 5 interface \"users\"", "vrf BLUE ip vrrp 5 interface \"users\" version v3", "vrf BLUE ip vrrp 5 interface \"users\" interval 50 accept", "vrf BLUE ip vrrp 5 interface \"users\" address 10.5.0.1", "vrf BLUE ip vrrp 5 interface \"users\" admin-state enable"]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
