.. _ale.aos8.aos8_vrf_module:

ale.aos8.aos8_vrf
*****************

**Resource module to configure VRF instances**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module creates and removes VRF (Virtual Routing and Forwarding) instances on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.
- The default VRF always exists. It is never created or removed, and it is not part of the gathered data.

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
     - A list of VRF instances.
   * - – ``create``
     - bool
     - Default: ``true``
     - Creates the VRF when it does not exist. With ``false``, the module only checks that the VRF exists, and fails when it does not.
   * - – ``default``
     - bool
     - Default: ``false``
     - Says that the entry is the default VRF, as ``config[].vrf_name=default`` does. No command is sent for the default VRF.
   * - – ``no_autoload_vrrp``
     - bool
     -
     - Does not load VRRP when a VRF with the ``max`` profile is created. It has no effect with the ``low`` profile, which never loads VRRP.
   * - – ``profile``
     - str
     - ``max``, ``low``
     - Profile of the VRF. The switch uses ``max`` when it is left out. ``low`` is meant for a VRF that only uses static and imported routes. The profile is chosen when the VRF is created.
   * - – ``vrf_name``
     - str / **required**
     -
     - Name of the VRF.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot chassis`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``, because the attributes of a VRF cannot be changed after its creation. ``overridden`` makes the whole resource match the task. Entries found on the switch that are not in the task are removed. ``deleted`` removes the given VRF instances and everything configured in them. Without ``config``, every VRF except the default one is removed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- Removing a VRF also removes everything configured in it, such as its IP interfaces. The switch does not ask for a confirmation.
- AOS cannot change the profile or the VRRP option of an existing VRF. The module fails when a task asks for it.

Examples
--------

.. code-block:: yaml

    - name: Create two VRF instances
      ale.aos8.aos8_vrf:
        config:
          - vrf_name: RED
          - vrf_name: BLUE
            profile: low
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf create RED profile max
    # vrf default
    # vrf create BLUE profile low
    # vrf default

    - name: Create a VRF without VRRP
      ale.aos8.aos8_vrf:
        config:
          - vrf_name: GREEN
            create: true
            profile: max
            no_autoload_vrrp: true
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf create GREEN profile max no-autoload-vrrp
    # vrf default

    - name: Check that a VRF exists, without creating it
      ale.aos8.aos8_vrf:
        config:
          - vrf_name: RED
            create: false
        state: merged

    # No command is sent: the switch already matches the task

    - name: Replace a VRF
      ale.aos8.aos8_vrf:
        config:
          - vrf_name: RED
            profile: max
        state: replaced

    # No command is sent: the switch already matches the task

    - name: Read the VRF instances from the switch
      ale.aos8.aos8_vrf:
        state: gathered

    - name: Keep only RED and BLUE (every other VRF except the default one is removed)
      ale.aos8.aos8_vrf:
        config:
          - vrf_name: RED
          - vrf_name: BLUE
            profile: low
        state: overridden

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no vrf GREEN

    - name: Show the commands for a VRF without connecting to the switch
      ale.aos8.aos8_vrf:
        config:
          - vrf_name: BLACK
            profile: low
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf create BLACK profile low
    # - vrf default

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_vrf:
        running_config: |
          vrf create RED profile max
          vrf create GREEN profile max no-autoload-vrrp
          vrf default
        state: parsed

    # Value returned as parsed
    # ------------------------
    # - vrf_name: RED
    #   create: true
    #   profile: max
    #   no_autoload_vrrp: false
    #   default: false
    # - vrf_name: GREEN
    #   create: true
    #   profile: max
    #   no_autoload_vrrp: true
    #   default: false

    - name: Remove a VRF and everything configured in it
      ale.aos8.aos8_vrf:
        config:
          - vrf_name: RED
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # no vrf RED

    - name: Remove every VRF except the default one
      ale.aos8.aos8_vrf:
        state: deleted

    # Commands sent to the switch (other entries found on the switch are removed in the same way)
    # -------------------------------------------------------------------------------------------
    # no vrf BLUE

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["vrf create RED profile max", "vrf default", "vrf create BLUE profile low", "vrf default"]``
   * - ``gathered``
     - list
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - list
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``[{"create": true, "default": false, "no_autoload_vrrp": false, "profile": "max", "vrf_name": "RED"}, {"create": true, "default": false, "no_autoload_vrrp": true, "profile": "max", "vrf_name": "GREEN"}]``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf create BLACK profile low", "vrf default"]``

Authors
-------

- ALE AOS8 Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
