.. _ale.aos8.aos8_ip_ospf_spf_timer_module:

ale.aos8.aos8_ip_ospf_spf_timer
*******************************

**Resource module to configure the OSPF SPF timers**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the SPF timers of OSPF in a VRF on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - The SPF timers. They apply to one VRF. At least one of them is needed, except with ``state=deleted`` and ``state=gathered``.
   * - – ``default``
     - bool
     -
     - Says that the entry is in the default VRF, which is the case when ``config.vrf_name`` is left out.
   * - – ``delay``
     - int
     -
     - Time between a change of the topology and the start of the SPF calculation, in seconds, from 0 to 65535.
   * - – ``hold``
     - int
     -
     - Time between two SPF calculations, in seconds, from 0 to 65535.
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
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` sets the given timers. A timer left out goes back to its default value. ``overridden`` does the same as ``replaced``. ``deleted`` puts both timers back to their default value, in the VRF given in ``config`` or in the default VRF. ``gathered`` reads the configuration of the VRF given in ``config`` from the switch, or of the default VRF, and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data for the default VRF, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_ospfv2``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- OSPF must be loaded in the VRF. ``ale.aos8.aos8_ip_load_ospf`` loads it.
- AOS removes this setting from its configuration when it has its default value, so ``deleted`` sets the default value. They are a delay of 5 seconds and a hold time of 10 seconds.

Examples
--------

.. code-block:: yaml

    - name: Set both SPF timers
      ale.aos8.aos8_ip_ospf_spf_timer:
        config:
          delay: 20
          hold: 35
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip ospf spf-timer delay 20
    # ip ospf spf-timer hold 35

    - name: Change one SPF timer
      ale.aos8.aos8_ip_ospf_spf_timer:
        config:
          delay: 0
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip ospf spf-timer delay 0

    - name: Set an SPF timer in a VRF
      ale.aos8.aos8_ip_ospf_spf_timer:
        config:
          vrf_name: RED
          hold: 50
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip ospf spf-timer hold 50

    - name: Read the SPF timers of the default VRF
      ale.aos8.aos8_ip_ospf_spf_timer:
        state: gathered

    - name: Read the SPF timers of a VRF
      ale.aos8.aos8_ip_ospf_spf_timer:
        config:
          vrf_name: RED
        state: gathered

    - name: Set only the hold time (the delay goes back to its default value)
      ale.aos8.aos8_ip_ospf_spf_timer:
        config:
          hold: 25
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # ip ospf spf-timer delay 5
    # ip ospf spf-timer hold 25

    - name: Go back to the default values
      ale.aos8.aos8_ip_ospf_spf_timer:
        config:
          delay: 5
          hold: 10
        state: overridden

    # Commands sent to the switch
    # ---------------------------
    # ip ospf spf-timer hold 10

    - name: Put the timers of a VRF back to their default values
      ale.aos8.aos8_ip_ospf_spf_timer:
        config:
          vrf_name: RED
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # vrf RED ip ospf spf-timer hold 10

    - name: Put the timers back to their default values
      ale.aos8.aos8_ip_ospf_spf_timer:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # ip ospf spf-timer delay 5
    # ip ospf spf-timer hold 10

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_ip_ospf_spf_timer:
        config:
          delay: 1
          hold: 2
          vrf_name: BLUE
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - vrf BLUE ip ospf spf-timer delay 1
    # - vrf BLUE ip ospf spf-timer hold 2

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_ospf_spf_timer:
        running_config: "ip ospf spf-timer delay 3 \nvrf RED ip ospf spf-timer hold 4 \n"
        state: parsed

    # Value returned as parsed
    # ------------------------
    # delay: 3
    # hold: 10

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip ospf spf-timer delay 20", "ip ospf spf-timer hold 35"]``
   * - ``gathered``
     - dict
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - dict
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``{"delay": 3, "hold": 10}``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["vrf BLUE ip ospf spf-timer delay 1", "vrf BLUE ip ospf spf-timer hold 2"]``

Authors
-------

- Samuel Yip Kah Yean (@samuelyip74)
- Mathias Guillemot (@mathias-gt)
