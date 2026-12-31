.. _ale.aos8.aos8_service_igmp_mld_proxy_module:

ale.aos8.aos8_service_igmp_mld_proxy
************************************

**Resource module to configure the IGMP and MLD proxy of an EVPN service**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the IGMP and MLD proxy of EVPN services on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - A list of EVPN services.
   * - – ``default``
     - bool
     -
     - Accepted for the same form as the other modules. An EVPN service is never in the default VRF.
   * - – ``igmp_mld_proxy``
     - str
     - ``enable``, ``disable``
     - Enables the proxy. It is needed, except with ``state=deleted``, or when the proxy is already enabled and ``state=merged``.
   * - – ``igmp_proxy``
     - str
     - ``enable``, ``disable``
     - Proxy for IGMP. The default value is ``enable`` once the proxy is enabled.
   * - – ``mld_proxy``
     - str
     - ``enable``, ``disable``
     - Proxy for MLD. The default value is ``enable`` once the proxy is enabled.
   * - – ``service_id``
     - int / **required**
     -
     - Number of the service.
   * - – ``smet_capability``
     - str
     - ``enable``, ``disable``
     - Selective multicast routes. The default value is ``enable`` once the proxy is enabled.
   * - – ``smet_on_multihome``
     - str
     - ``df``, ``all``
     - Which switches of an Ethernet segment announce the selective multicast routes: the designated forwarder, ``df``, or ``all``. The default value is ``df``. AOS refuses to change it while the proxy is enabled. The module disables the proxy and enables it again.
   * - – ``vrf_name``
     - str
     -
     - Name of the VRF of the service. The module reads it from the switch, so it is only checked.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot svcmgr`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes each given entry match the task exactly. Attributes that are left out go back to their default value. ``overridden`` makes the whole resource match the task. The proxy of the services that are not in the task is disabled, in every VRF. ``deleted`` disables the proxy of the given services. Without ``config``, this is done for every service. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_service_vxlan``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- The service must exist, with BGP EVPN. ``ale.aos8.aos8_service_vxlan`` creates it.
- AOS keeps ``config[].smet_on_multihome`` when the proxy is disabled, but does not show it. The module sets it each time it enables the proxy.

Examples
--------

.. code-block:: yaml

    - name: Enable the proxy on two services, with options on the second one
      ale.aos8.aos8_service_igmp_mld_proxy:
        config:
          - service_id: 1300
            igmp_mld_proxy: enable
            vrf_name: RED
            igmp_proxy: enable
          - service_id: 1301
            igmp_mld_proxy: enable
            vrf_name: RED
            mld_proxy: disable
            smet_on_multihome: all
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 igmp-mld-proxy enable smet-on-multihome df
    # vrf RED service 1301 igmp-mld-proxy enable smet-on-multihome all
    # vrf RED service 1301 igmp-mld-proxy enable igmp-proxy enable mld-proxy disable smet-capability enable

    - name: Give a service that has the proxy and a new one in the same list
      ale.aos8.aos8_service_igmp_mld_proxy:
        config:
          - service_id: 1300
            igmp_mld_proxy: enable
            mld_proxy: enable
            smet_capability: enable
            smet_on_multihome: df
          - service_id: 1302
            igmp_mld_proxy: enable
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1302 igmp-mld-proxy enable smet-on-multihome df

    - name: Change the options of a service
      ale.aos8.aos8_service_igmp_mld_proxy:
        config:
          - service_id: 1300
            igmp_proxy: disable
            smet_capability: disable
          - service_id: 1301
            smet_on_multihome: df
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 igmp-mld-proxy enable igmp-proxy disable mld-proxy enable smet-capability disable
    # vrf RED service 1301 igmp-mld-proxy disable
    # vrf RED service 1301 igmp-mld-proxy enable smet-on-multihome df
    # vrf RED service 1301 igmp-mld-proxy enable igmp-proxy enable mld-proxy disable smet-capability enable

    - name: Read the proxy of the services from the switch
      ale.aos8.aos8_service_igmp_mld_proxy:
        state: gathered

    - name: Make a service match the task exactly (the options left out go back to their default value)
      ale.aos8.aos8_service_igmp_mld_proxy:
        config:
          - service_id: 1300
            igmp_mld_proxy: enable
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 igmp-mld-proxy enable igmp-proxy enable mld-proxy enable smet-capability enable

    - name: Keep the proxy of one service (it is disabled on the others)
      ale.aos8.aos8_service_igmp_mld_proxy:
        config:
          - service_id: 1300
            igmp_mld_proxy: enable
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # vrf RED service 1301 igmp-mld-proxy disable
    # vrf RED service 1302 igmp-mld-proxy disable

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_service_igmp_mld_proxy:
        config:
          - service_id: 100
            igmp_mld_proxy: enable
            vrf_name: BLUE
          - service_id: 130
            igmp_mld_proxy: enable
            default: true
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf BLUE service 100 igmp-mld-proxy enable smet-on-multihome df
    # - service 130 igmp-mld-proxy enable smet-on-multihome df

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_service_igmp_mld_proxy:
        running_config: |
          vrf RED service 100 igmp-mld-proxy enable mld-proxy disable  smet-on-multihome all
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - service_id: 100
    #   igmp_mld_proxy: enable
    #   vrf_name: RED
    #   mld_proxy: disable
    #   smet_on_multihome: all

    - name: Disable the proxy of a service
      ale.aos8.aos8_service_igmp_mld_proxy:
        config:
          - service_id: 1300
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1300 igmp-mld-proxy disable

    - name: Disable the proxy of every service
      ale.aos8.aos8_service_igmp_mld_proxy:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED service 1301 igmp-mld-proxy disable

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["vrf RED service 1300 igmp-mld-proxy enable smet-on-multihome df", "vrf RED service 1301 igmp-mld-proxy enable smet-on-multihome all", "vrf RED service 1301 igmp-mld-proxy enable igmp-proxy enable mld-proxy disable smet-capability enable"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"igmp_mld_proxy": "enable", "mld_proxy": "disable", "service_id": 100, "smet_on_multihome": "all", "vrf_name": "RED"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf BLUE service 100 igmp-mld-proxy enable smet-on-multihome df", "service 130 igmp-mld-proxy enable smet-on-multihome df"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
