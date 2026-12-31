.. _ale.aos8.aos8_lldp_neighbors_module:

ale.aos8.aos8_lldp_neighbors
****************************

**Read the LLDP neighbors of a switch**

Version added: 1.2.0

.. contents::
   :local:
   :depth: 1

Synopsis
--------

- This module reads the LLDP data of an Alcatel-Lucent Enterprise OmniSwitch running AOS 8: its own identity, its ports and its neighbors.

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
     - Text to convert into structured data. Only used with ``state=parsed``. Give the outputs of ``show lldp local-system``, ``show lldp local-port`` and ``show lldp remote-system`` from the switch, in this order, separated by a line ``---SPLIT---``.
   * - ``state``
     - str
     - ``gathered`` (default), ``parsed``
     - What the module does. It never changes the switch. ``gathered`` reads the switch and returns the data as ``gathered``. ``parsed`` converts the text given in ``running_config``, returned as ``parsed``, without connecting to the switch.

Notes
-----

- Tested against Alcatel-Lucent Enterprise OmniSwitch AOS 8.11.162.R01 and 8.11.69.R02.
- This module works with connection ``ansible.netcommon.network_cli``.
- A neighbor gives the number of its port, for example ``1002``. The ``local_port_map`` read from that neighbor gives the name of the port.
- The filter P(ale.aos8.aos8_lldp_links#filter) makes a list of links from this data.

Examples
--------

.. code-block:: yaml

    - name: Read the LLDP neighbors of the switch
      ale.aos8.aos8_lldp_neighbors:
        state: gathered

    - name: Convert command output into structured data
      ale.aos8.aos8_lldp_neighbors:
        running_config: |2
            Chassis ID                   = 00:d0:1a:c1:ab:2b,
            System Name                  = leaf2,
            Management IP Address        = 1.1.1.1,
          ---SPLIT---
          Local Port 1/1/1 LLDP Info:
            Port ID                     = 1001 (Locally assigned),
          Local Port 1/1/25A LLDP Info:
            Port ID                     = 1025 (Locally assigned),
          ---SPLIT---
          Remote LLDP nearest-bridge Agents on Local Port 1/1/1:

              Chassis 00:d0:1a:c1:ab:ff, Port 1003:
                Remote ID                   = 1,
                System Name                 = (null),
        state: parsed

    # Value returned as parsed
    # ------------------------
    # local_chassis_id: 00:d0:1a:c1:ab:2b
    # local_system_name: leaf2
    # local_mgmt_ip: 1.1.1.1
    # local_port_map:
    #   '1001': 1/1/1
    #   '1025': 1/1/25A
    # neighbors:
    #   - local_port: 1/1/1
    #     remote_chassis_id: 00:d0:1a:c1:ab:ff
    #     remote_port_id: '1003'
    #     remote_system_name: null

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
     - The data read from the switch. Sample: ``{"local_chassis_id": "00:d0:1a:c1:ab:2b", "local_mgmt_ip": "1.1.1.1", "local_port_map": {"1001": "1/1/1", "1025": "1/1/25A"}, "local_system_name": "leaf2", "neighbors": [{"local_port": "1/1/1", "remote_chassis_id": "00:d0:1a:c1:ab:ff", "remote_port_id": "1003", "remote_system_name": null}]}``
   * - ``parsed``
     - dict
     - when ``state`` is ``parsed``
     - The data built from ``running_config``, in the same format as ``gathered``. Sample: ``{"local_chassis_id": "00:d0:1a:c1:ab:2b", "local_mgmt_ip": "1.1.1.1", "local_port_map": {"1001": "1/1/1", "1025": "1/1/25A"}, "local_system_name": "leaf2", "neighbors": [{"local_port": "1/1/1", "remote_chassis_id": "00:d0:1a:c1:ab:ff", "remote_port_id": "1003", "remote_system_name": null}]}``

Authors
-------

- ALE Ansible Team (@ale-nsa-team)
- Mathias Guillemot (@mathias-gt)
