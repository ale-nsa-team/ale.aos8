.. _ale.aos8.aos8_evpn_global_module:

ale.aos8.aos8_evpn_global
*************************

**Resource module to configure the place of a switch in an EVPN fabric**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module sets the role of an Alcatel-Lucent Enterprise OmniSwitch running AOS 8 in an EVPN fabric, and its site and pod identifiers.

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
     - The place of the switch in the fabric.
   * - – ``node_type``
     - str
     - ``leaf``, ``border-leaf``, ``spine``, ``border-spine``, ``super-spine``
     - Role of the switch. The default value is ``leaf``.
   * - – ``pod_id``
     - int
     -
     - Pod identifier, from 1 to 255. It goes with ``config.site_id``.
   * - – ``site_id``
     - str
     -
     - Site identifier, two bytes separated by a dot, for example ``1.1``. It goes with ``config.pod_id``.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot svcmgr`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes the configuration match the task exactly. The options that are left out go back to their default value or are removed. ``overridden`` does the same as ``replaced``. ``deleted`` puts the role back to ``leaf`` and removes the identifiers. ``config`` is not needed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- AOS cannot change the site and pod identifiers. The module removes them and sets the new ones.
- The site and pod identifiers are for the border leaves and the border spines.

Examples
--------

.. code-block:: yaml

    - name: Make the switch a border leaf of a site
      ale.aos8.aos8_evpn_global:
        config:
          node_type: border-leaf
          site_id: '1.1'
          pod_id: 1
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # service bgp-evpn node-type border-leaf
    # service bgp-evpn site-id 1.1 pod-id 1

    - name: Change the pod only
      ale.aos8.aos8_evpn_global:
        config:
          pod_id: 2
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # no service bgp-evpn site-id
    # service bgp-evpn site-id 1.1 pod-id 2

    - name: Read the place of the switch in the fabric
      ale.aos8.aos8_evpn_global:
        state: gathered

    - name: Make the switch a spine (the identifiers left out are removed)
      ale.aos8.aos8_evpn_global:
        config:
          node_type: spine
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # no service bgp-evpn site-id
    # service bgp-evpn node-type spine

    - name: Make the switch a border spine, overridden state
      ale.aos8.aos8_evpn_global:
        config:
          node_type: border-spine
          site_id: '1.2'
          pod_id: 3
        state: overridden

    # Commands sent to the switch
    # ---------------------------
    # service bgp-evpn node-type border-spine
    # service bgp-evpn site-id 1.2 pod-id 3

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_evpn_global:
        config:
          node_type: super-spine
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - service bgp-evpn node-type super-spine

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_evpn_global:
        running_config: "service bgp-evpn node-type border-leaf \nservice bgp-evpn site-id 1.1 pod-id 1\n"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # node_type: border-leaf
    # site_id: '1.1'
    # pod_id: 1

    - name: Remove the configuration
      ale.aos8.aos8_evpn_global:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no service bgp-evpn site-id
    # service bgp-evpn node-type leaf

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["service bgp-evpn node-type border-leaf", "service bgp-evpn site-id 1.1 pod-id 1"]``
   * - ``gathered``
     - dict
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - dict
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``{"node_type": "border-leaf", "pod_id": 1, "site_id": "1.1"}``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["service bgp-evpn node-type super-spine"]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
