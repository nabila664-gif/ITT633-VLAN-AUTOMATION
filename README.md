# ITT633 – VLAN Network Automation

## Project Overview
This project focuses on VLAN network automation and verification using Python, Open vSwitch and GNS3.

The project demonstrates how VLAN configurations can be checked across multiple Open vSwitch devices using a Python automation script.

## Network Topology
The network consists of:
- 3 Open vSwitch devices:
  - OVS1-CORE
  - OVS2-ACCESS
  - OVS3-ACCESS
- 6 VPCS end devices
- 1 Automation Host

## VLAN Configuration

| PC | VLAN | IP Address |
|---|---:|---|
| PC1 | 10 | 192.168.10.11/24 |
| PC2 | 20 | 192.168.20.12/24 |
| PC3 | 30 | 192.168.30.13/24 |
| PC4 | 10 | 192.168.10.14/24 |
| PC5 | 20 | 192.168.20.15/24 |
| PC6 | 50 | 192.168.50.16/24 |

## Project Files
- `VLAN GROUP PROJECT.gns3project` – Portable GNS3 project.
- `m2_network_automation.py` – Python automation and verification script.
- `m2_verification_report.txt` – Automated verification report.

## Verification Results
The Python verification script performed 11 configuration checks across the three Open vSwitch devices.

**Result: 11 PASS, 0 FAIL.**

Connectivity tests:
- PC1 to PC4 (VLAN 10): Successful.
- PC2 to PC5 (VLAN 20): Successful.

## Requirements
- Windows computer
- GNS3 Desktop
- GNS3 VM
- Oracle VirtualBox
- Docker image: `gns3/openvswitch:latest`
- Python 3

## Setup Instructions
1. Install GNS3 Desktop.
2. Install Oracle VirtualBox.
3. Download and import the GNS3 VM.
4. Configure GNS3 Desktop to use the GNS3 VM.
5. Obtain the required Open vSwitch Docker image.
6. Download this repository.
7. Import/open the portable GNS3 project in GNS3.
8. Start the network devices and test the topology.

## Member 2 – Network Automation
Member 2 worked on VLAN configuration verification and Python-based network automation.

The automation script connects to the Open vSwitch console and checks the expected access-port and trunk-port configurations.

## Notes
The portable GNS3 project requires the appropriate GNS3 VM and Docker image to be available on the computer before the topology can run.
