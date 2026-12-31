.. _ale.aos8.aos8_config_backup_module:

ale.aos8.aos8_config_backup
***************************

**Read what describes a configuration backup**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module reads the AOS versions, the running directory and the certify status of an Alcatel-Lucent Enterprise OmniSwitch running AOS 8. They describe a backup of its configuration.
- It does not make the backup. Create the snapshot with ``ale.aos8.aos8_command`` and the command ``configuration snapshot all``, and copy the file with ``ansible.netcommon.net_get``.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 22 14 20 44

   * - Parameter
     - Type
     - Choices / default
     - Comments
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the outputs of ``show microcode``, ``show microcode working``, ``show microcode certified``, ``show running-directory`` and ``show system`` from the switch, in this order, separated by a line ``---SPLIT---``. The last one is optional.
   * - ``state``
     - str
     - ``gathered`` (default), ``parsed``
     - What the module does. It never changes the switch. ``gathered`` reads the switch and returns the data as ``gathered``. ``parsed`` converts the text given in ``running_config``, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.

Examples
--------

.. code-block:: yaml

    - name: Read what describes a backup of the switch
      ale.aos8.aos8_config_backup:
        state: gathered

    - name: Convert command output into structured data
      ale.aos8.aos8_config_backup:
        running_config: |2
             /flash/working
             Package           Release                 Size      Description         Secure Boot
          -----------------+-------------------------+--------+---------------------+------------
          Kaos.img          8.11.162.R01 relman@ba1a  -------- Alcatel-Lucent OS         No
          ---SPLIT---
             /flash/working
             Package           Release                 Size      Description         Secure Boot
          -----------------+-------------------------+--------+---------------------+------------
          Kaos.img          8.11.162.R01 relman@ba1a  -------- Alcatel-Lucent OS         No
          ---SPLIT---
             /flash/working
             Package           Release                 Size      Description         Secure Boot
          -----------------+-------------------------+--------+---------------------+------------
          Kaos.img          8.11.162.R01 relman@ba1a  -------- Alcatel-Lucent OS         No
          ---SPLIT---
          CONFIGURATION STATUS
            Running CMM              : MASTER-PRIMARY,
            Running configuration    : WORKING,
            Certify/Restore Status   : CERTIFY NEEDED
          SYNCHRONIZATION STATUS
            Running Configuration    : NOT SYNCHRONIZED
          ---SPLIT---
          System:
            Description:  Alcatel-Lucent Enterprise OS687024-SIM 8.11.162.R01 GA, August 19, 2026.,
        state: parsed

    # Value returned as parsed
    # ------------------------
    # aos_version: 8.11.162.R01
    # working_version: 8.11.162.R01
    # certified_version: 8.11.162.R01
    # platform: OS687024-SIM
    # running_directory: working
    # certify_status: not_certified
    # synchronize_status: NOT SYNCHRONIZED
    # snapshot_path: /flash/netbox_backup.snap

Return values
-------------

.. list-table::
   :header-rows: 1
   :widths: 22 14 20 44

   * - Key
     - Type
     - Returned
     - Description
   * - ``gathered``
     - dict
     - when ``state`` is ``gathered``
     - The data read from the switch. Sample: ``{"aos_version": "8.11.162.R01", "certified_version": "8.11.162.R01", "certify_status": "not_certified", "platform": "OS687024-SIM", "running_directory": "working", "snapshot_path": "/flash/netbox_backup.snap", "synchronize_status": "NOT SYNCHRONIZED", "working_version": "8.11.162.R01"}``
   * - ``parsed``
     - dict
     - when ``state`` is ``parsed``
     - The data built from ``running_config``, in the same format as ``gathered``. Sample: ``{"aos_version": "8.11.162.R01", "certified_version": "8.11.162.R01", "certify_status": "not_certified", "platform": "OS687024-SIM", "running_directory": "working", "snapshot_path": "/flash/netbox_backup.snap", "synchronize_status": "NOT SYNCHRONIZED", "working_version": "8.11.162.R01"}``

Authors
-------

- ALE Ansible Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
