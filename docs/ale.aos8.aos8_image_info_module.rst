.. _ale.aos8.aos8_image_info_module:

ale.aos8.aos8_image_info
************************

**List the AOS image files of a switch**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module lists the image files in a flash directory of an Alcatel-Lucent Enterprise OmniSwitch running AOS 8, with their release and their size.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 22 14 20 44

   * - Parameter
     - Type
     - Choices / default
     - Comments
   * - ``directory``
     - str
     - Default: ``/flash/working``
     - Flash directory to read.
   * - ``running_config``
     - str
     -
     - Text to convert into structured data. Only used with ``state=parsed``. Give the output of ``show microcode working`` from the switch.
   * - ``state``
     - str
     - ``gathered`` (default), ``parsed``
     - What the module does. It never changes the switch. ``gathered`` reads the switch and returns the data as ``gathered``. ``parsed`` converts the text given in ``running_config``, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- The release comes from ``show microcode``, which AOS only gives for the working and certified directories. In another directory it is empty.

Examples
--------

.. code-block:: yaml

    - name: List the images of the working directory
      ale.aos8.aos8_image_info:
        state: gathered

    - name: List the images of another directory
      ale.aos8.aos8_image_info:
        directory: /flash/certified

    - name: Convert command output into structured data
      ale.aos8.aos8_image_info:
        running_config: |2
             /flash/working
             Package           Release                 Size      Description         Secure Boot
          -----------------+-------------------------+--------+---------------------+------------
          Nos.img           8.10.302.R03              80683008 Alcatel-Lucent OS         No
        state: parsed

    # Value returned as parsed
    # ------------------------
    # directory: /flash/working
    # images:
    #   - filename: Nos.img
    #     release: 8.10.302.R03
    #     size_bytes: 80683008
    #     full_path: /flash/working/Nos.img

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
     - The data read from the switch. Sample: ``{"directory": "/flash/working", "images": [{"filename": "Nos.img", "full_path": "/flash/working/Nos.img", "release": "8.10.302.R03", "size_bytes": 80683008}]}``
   * - ``parsed``
     - dict
     - when ``state`` is ``parsed``
     - The data built from ``running_config``, in the same format as ``gathered``. Sample: ``{"directory": "/flash/working", "images": [{"filename": "Nos.img", "full_path": "/flash/working/Nos.img", "release": "8.10.302.R03", "size_bytes": 80683008}]}``

Authors
-------

- ALE Ansible Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
