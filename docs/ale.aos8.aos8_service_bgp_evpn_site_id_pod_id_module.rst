.. _ale.aos8.aos8_service_bgp_evpn_site_id_pod_id_module:

ale.aos8.aos8_service_bgp_evpn_site_id_pod_id
*********************************************

**Resource module to configure the site and the pod of a switch in an EVPN fabric**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the site and pod identifiers of the border leaves and border spines of an EVPN fabric, on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - The identifiers. They are both needed, except with ``state=deleted``.
   * - – ``pod_id``
     - int
     -
     - Pod identifier, from 1 to 255.
   * - – ``site_id``
     - str
     -
     - Site identifier, two bytes separated by a dot, for example ``1.1``.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot svcmgr`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` does the same as ``merged``. ``deleted`` removes the identifiers. ``config`` is not needed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_evpn_global``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- AOS cannot change the identifiers. The module removes them and sets the new ones.

Examples
--------

.. code-block:: yaml

    - name: Set the site and pod identifiers
      ale.aos8.aos8_service_bgp_evpn_site_id_pod_id:
        config:
          site_id: '1.1'
          pod_id: 1
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # service bgp-evpn site-id 1.1 pod-id 1

    - name: Change the pod only
      ale.aos8.aos8_service_bgp_evpn_site_id_pod_id:
        config:
          pod_id: 2
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # no service bgp-evpn site-id
    # service bgp-evpn site-id 1.1 pod-id 2

    - name: Read the identifiers from the switch
      ale.aos8.aos8_service_bgp_evpn_site_id_pod_id:
        state: gathered

    - name: Change both identifiers, replaced state
      ale.aos8.aos8_service_bgp_evpn_site_id_pod_id:
        config:
          site_id: '2.2'
          pod_id: 1
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # no service bgp-evpn site-id
    # service bgp-evpn site-id 2.2 pod-id 1

    - name: Change both identifiers, overridden state
      ale.aos8.aos8_service_bgp_evpn_site_id_pod_id:
        config:
          site_id: '2.3'
          pod_id: 4
        state: overridden

    # Commands sent to the switch
    # ---------------------------
    # no service bgp-evpn site-id
    # service bgp-evpn site-id 2.3 pod-id 4

    - name: Show the command without connecting to the switch
      ale.aos8.aos8_service_bgp_evpn_site_id_pod_id:
        config:
          site_id: '1.2'
          pod_id: 3
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - service bgp-evpn site-id 1.2 pod-id 3

    - name: Convert a configuration line into structured data
      ale.aos8.aos8_service_bgp_evpn_site_id_pod_id:
        running_config: |
          service bgp-evpn site-id 1.2 pod-id 3
        state: parsed

    # Value returned as parsed
    # ------------------------
    # site_id: '1.2'
    # pod_id: 3

    - name: Remove the identifiers
      ale.aos8.aos8_service_bgp_evpn_site_id_pod_id:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no service bgp-evpn site-id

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["service bgp-evpn site-id 1.1 pod-id 1"]``
   * - ``gathered``
     - dict
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - dict
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``{"pod_id": 3, "site_id": "1.2"}``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["service bgp-evpn site-id 1.2 pod-id 3"]``

Authors
-------

- Alcatel-Lucent Enterprise Development Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
