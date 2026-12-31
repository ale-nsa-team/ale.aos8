.. _ale.aos8.aos8_logging_global_module:

ale.aos8.aos8_logging_global
****************************

**Resource module to configure the switch log**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module manages the messages of the switch log that are shown on the console of Alcatel-Lucent Enterprise OmniSwitch devices running AOS 8.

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
     - The configuration of the switch log.
   * - – ``console``
     - dict
     -
     - The messages on the console.
   * - – – ``severity``
     - str
     - ``alarm``, ``error``, ``alert``, ``warning``, ``info``, ``debug1``, ``debug2``, ``debug3``
     - The least important messages to show, in the order of the list. The default value is ``info``. It cannot be given with ``config.console.state=disabled``.
   * - – – ``state``
     - str
     - ``enabled``, ``disabled``
     - ``disabled`` shows no message. ``enabled`` without ``config.console.severity`` shows the messages of the default level.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show configuration snapshot system`` from the switch.
   * - ``state``
     - str
     - ``merged`` (default), ``replaced``, ``overridden``, ``deleted``, ``gathered``, ``rendered``, ``parsed``
     - What the module does with the given configuration. ``merged`` adds the given configuration to the switch and changes only the attributes that are given. ``replaced`` makes the configuration match the task exactly. ``overridden`` does the same as ``replaced``. ``deleted`` shows the messages of the default level again. ``config`` is not needed. ``gathered`` reads the configuration from the switch and returns it as ``gathered``. Nothing is changed. ``rendered`` returns the commands for the given configuration as ``rendered``, without connecting to the switch. ``parsed`` converts the text given in ``running_config`` into structured data, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- After a change, the configuration is saved to flash with ``write memory flash-synchro``, unless ``ansible_aos_write_memory_flash`` is set to ``false``. Saving needs ``ansible_command_timeout`` to be 60 seconds or more.

Examples
--------

.. code-block:: yaml

    - name: Show no message on the console
      ale.aos8.aos8_logging_global:
        config:
          console:
            state: disabled
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # swlog console level off

    - name: Read the configuration from the switch
      ale.aos8.aos8_logging_global:
        state: gathered

    - name: Show the warnings and what is more important
      ale.aos8.aos8_logging_global:
        config:
          console:
            severity: warning
        state: merged

    # Commands sent to the switch
    # ---------------------------
    # swlog console level warning

    - name: Make the configuration match the task exactly
      ale.aos8.aos8_logging_global:
        config:
          console:
            severity: error
        state: replaced

    # Commands sent to the switch
    # ---------------------------
    # swlog console level error

    - name: Show the commands without connecting to the switch
      ale.aos8.aos8_logging_global:
        config:
          console:
            severity: alert
        state: rendered

    # Value returned as rendered
    # --------------------------
    # - swlog console level alert

    - name: Convert configuration lines into structured data
      ale.aos8.aos8_logging_global:
        running_config: |
          system timezone PST
          swlog console level off
        state: parsed

    # Value returned as parsed
    # ------------------------
    # console:
    #   state: disabled

    - name: Go back to the default level
      ale.aos8.aos8_logging_global:
        state: deleted

    # Commands sent to the switch
    # ---------------------------
    # swlog console level info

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
     - The commands sent to the switch. In check mode, the commands that would be sent. Sample: ``["swlog console level off"]``
   * - ``gathered``
     - dict
     - when ``state`` is ``gathered``
     - The configuration read from the switch.
   * - ``parsed``
     - dict
     - when ``state`` is ``parsed``
     - The structured data built from ``running_config``. Sample: ``{"console": {"state": "disabled"}}``
   * - ``rendered``
     - list
     - when ``state`` is ``rendered``
     - The commands for the given configuration. Sample: ``["swlog console level alert"]``

Authors
-------

- Mathias Guillemot (@mathias-gt)
