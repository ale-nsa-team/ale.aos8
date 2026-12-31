.. _ale.aos8.aos8_ip_bfd_echo_interval_module:

ale.aos8.aos8_ip_bfd_echo_interval
**********************************

**Resource module to configure the BFD minimum echo receive interval**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the BFD minimum echo receive interval of the switch on Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - The BFD minimum echo receive interval.
   * - – ``echo_interval``
     - int / **required**
     -
     - Minimum echo receive interval, in milliseconds.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot bfd`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` does the same as ``merged``. ``overridden`` does the same as ``merged``. ``deleted`` puts the setting back to its default value. ``config`` is not needed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- In new playbooks, prefer ``ale.aos8.aos8_bfd_global``, which has the options of several modules in one.
- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.
- AOS refuses the change while BFD is enabled. Disable it first with ``ale.aos8.aos8_ip_bfd_admin_state``. The module does not do it, because it stops every BFD session.
- BFD interfaces that already exist keep the value they had. AOS then shows it in their own configuration.
- AOS removes this setting from its configuration when it has its default value, so ``deleted`` sets the default value. It is 300.

Examples
--------

.. code-block:: yaml

    - name: Set the BFD minimum echo receive interval
      ale.aos8.aos8_ip_bfd_echo_interval:
        config:
          echo_interval: 200
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # ip bfd echo-interval 200

    - name: Set another BFD minimum echo receive interval, replaced state
      ale.aos8.aos8_ip_bfd_echo_interval:
        config:
          echo_interval: 350
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # ip bfd echo-interval 350

    - name: Read the BFD minimum echo receive interval from the switch
      ale.aos8.aos8_ip_bfd_echo_interval:
        state: gathered

    - name: Set another BFD minimum echo receive interval, overridden state
      ale.aos8.aos8_ip_bfd_echo_interval:
        config:
          echo_interval: 200
        state: overridden

    # Commands sent to the switch
    # ---------------------------
    # ip bfd echo-interval 200

    - name: Put the BFD minimum echo receive interval back to its default value
      ale.aos8.aos8_ip_bfd_echo_interval:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # ip bfd echo-interval 300

    - name: Show the command without connecting to the switch
      ale.aos8.aos8_ip_bfd_echo_interval:
        config:
          echo_interval: 100
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - ip bfd echo-interval 100

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_ip_bfd_echo_interval:
        running_config: |
          ip bfd echo-interval 200
          ip bfd interface "t20" echo-interval 300
        state: parsed

    # Value returned as parsed
    # ------------------------
    # echo_interval: 200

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["ip bfd echo-interval 200"]``
   * - ``gathered``
     - dict
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - dict
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``{"echo_interval": 200}``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["ip bfd echo-interval 100"]``

Authors
-------

- ALE AOS8 Collection (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
