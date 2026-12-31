.. _ale.aos8.aos8_ip_interface_rtr_port_module:

ale.aos8.aos8_ip_interface_rtr_port
***********************************

**Resource module to configure router ports**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages router ports on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8. A router port is an IP interface bound to one port or link aggregate, through a VLAN that nothing else uses.
- Only the IP interfaces bound to a router port are part of this resource.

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
     - A list of router ports.
   * - – ``address``
     - str
     -
     - IPv4 address of the interface. A prefix length can be added, as in ``10.0.0.1/24``, in place of ``config[].mask``.
   * - – ``default``
     - bool
     -
     - Says that the entry is in the default VRF, which is the case when ``config[].vrf_name`` is left out.
   * - – ``if_name``
     - str / **required**
     -
     - Name of the IP interface. It is case sensitive and can contain spaces.
   * - – ``ifindex``
     - int
     -
     - Index of the interface. This value is read from the switch and returned by the module. It is ignored when given in a task.
   * - – ``linkagg``
     - int
     -
     - Link aggregate. Mutually exclusive with ``config[].port``.
   * - – ``mask``
     - str
     -
     - Subnet mask of the interface.
   * - – ``port``
     - str
     -
     - Port, as in ``1/1/1``. Mutually exclusive with ``config[].linkagg``.
   * - – ``port_type``
     - str
     - ``port``, ``linkagg``
     - Type of the router port. It follows from ``config[].port`` or ``config[].linkagg`` when it is left out.
   * - – ``tag_mode``
     - str
     - ``tagged``, ``untagged``
     - Says if the traffic is tagged with the VLAN.
   * - – ``vlan``
     - int
     -
     - VLAN used by the router port.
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
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given entry match the task exactly. Attributes that are left out go back to their default value. ``overridden`` makes the whole resource match the task. Router ports found on the switch that are not in the task are removed, in every VRF. Other IP interfaces are left alone. ``deleted`` removes the given entries. Without ``config``, every entry of this resource is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_l3_interfaces``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The VLAN of a router port must not exist on the switch. AOS manages it with the router port.
- AOS cannot change the VLAN, the port or the tagging of a router port. The module removes the IP interface and creates it again.
- ``config[].vlan``, ``config[].tag_mode`` and either ``config[].port`` or ``config[].linkagg`` are needed, except with ``state=deleted``.

Examples
--------

.. code-block:: yaml

    - name: Create router ports on a port, on a link aggregate and in a VRF
      ale.aos8.aos8_ip_interface_rtr_port:
        config:
          - if_name: rp100
            vlan: 4080
            address: 10.40.0.1
            mask: 255.255.255.0
            port: 1/1/5
            tag_mode: untagged
          - if_name: rp101
            vlan: 4081
            address: 10.41.0.1
            mask: 255.255.255.0
            linkagg: 7
            tag_mode: tagged
          - if_name: rp102
            vlan: 4082
            vrf_name: RED
            address: 10.42.0.1
            mask: 255.255.255.0
            port: 1/1/6
            tag_mode: untagged
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip interface "rp100" address 10.40.0.1 mask 255.255.255.0 vlan 4080 rtr-port port 1/1/5 untagged
    # ip interface "rp101" address 10.41.0.1 mask 255.255.255.0 vlan 4081 rtr-port linkagg 7 tagged
    # vrf RED ip interface "rp102" address 10.42.0.1 mask 255.255.255.0 vlan 4082 rtr-port port 1/1/6 untagged

    - name: Change the address of a router port
      ale.aos8.aos8_ip_interface_rtr_port:
        config:
          - if_name: rp100
            vlan: 4080
            address: 10.40.0.2
            mask: 255.255.255.0
            port: 1/1/5
            tag_mode: untagged
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip interface "rp100" address 10.40.0.2 mask 255.255.255.0

    - name: Move a router port to another port (the interface is created again)
      ale.aos8.aos8_ip_interface_rtr_port:
        config:
          - if_name: rp100
            vlan: 4080
            address: 10.40.0.2
            mask: 255.255.255.0
            port: 1/1/8
            tag_mode: tagged
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # no ip interface "rp100"
    # ip interface "rp100" address 10.40.0.2 mask 255.255.255.0 vlan 4080 rtr-port port 1/1/8 tagged

    - name: Read the router ports from the switch
      ale.aos8.aos8_ip_interface_rtr_port:
        state: gathered

    - name: Keep only rp100 (every other router port is removed)
      ale.aos8.aos8_ip_interface_rtr_port:
        config:
          - if_name: rp100
            vlan: 4080
            address: 10.40.0.2
            mask: 255.255.255.0
            port: 1/1/8
            tag_mode: tagged
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no ip interface "rp101"
    # vrf RED no ip interface "rp102"

    - name: Show the command for a router port without connecting to the switch
      ale.aos8.aos8_ip_interface_rtr_port:
        config:
          - if_name: uplink
            vlan: 4000
            address: 10.0.0.1/31
            linkagg: 1
            tag_mode: untagged
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip interface "uplink" address 10.0.0.1 mask 255.255.255.254 vlan 4000 rtr-port linkagg 1 untagged

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_interface_rtr_port:
        running_config: |
          ip interface "users" address 10.20.0.1 mask 255.255.255.0 vlan 20 ifindex 1
          ip interface "uplink" address 10.44.0.1 mask 255.255.255.0 vlan 4084 rtr-port linkagg 7 untagged ifindex 12
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - if_name: uplink
    #   port_type: linkagg
    #   tag_mode: untagged
    #   vlan: 4084
    #   linkagg: 7
    #   address: 10.44.0.1
    #   mask: 255.255.255.0
    #   ifindex: 12

    - name: Remove a router port
      ale.aos8.aos8_ip_interface_rtr_port:
        config:
          - if_name: rp100
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip interface "rp100"

    - name: Remove every router port
      ale.aos8.aos8_ip_interface_rtr_port:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no ip interface "rp105"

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip interface \"rp100\" address 10.40.0.1 mask 255.255.255.0 vlan 4080 rtr-port port 1/1/5 untagged", "ip interface \"rp101\" address 10.41.0.1 mask 255.255.255.0 vlan 4081 rtr-port linkagg 7 tagged", "vrf RED ip interface \"rp102\" address 10.42.0.1 mask 255.255.255.0 vlan 4082 rtr-port port 1/1/6 untagged"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"address": "10.44.0.1", "if_name": "uplink", "ifindex": 12, "linkagg": 7, "mask": "255.255.255.0", "port_type": "linkagg", "tag_mode": "untagged", "vlan": 4084}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["ip interface \"uplink\" address 10.0.0.1 mask 255.255.255.254 vlan 4000 rtr-port linkagg 1 untagged"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
