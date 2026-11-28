# Layer 01 - Lab Environment

## Overview

This layer describes the virtual infrastructure used to build and test the Mini-SOC lab.

The environment runs on VMware Workstation and consists of three virtual machines connected through an isolated Host-only network.

## Infrastructure

| Component | Configuration |
|---|---|
| Hypervisor | VMware Workstation |
| Host OS | Windows 11 |
| Virtual Network | VMnet2 |
| Network Type | Host-only |
| Subnet | 192.168.246.0/24 |

## Virtual Machines

### 1. sysadmin
- OS: Ubuntu Server 24.04.4
- Role: Wazuh Manager and Suricata IDS
- IP: 192.168.246.146

### 2. agent
- OS: Ubuntu Server 24.04.4
- Role: Wazuh Agent and DVWA
- IP: 192.168.246.147

### 3. kali
- OS: Kali Linux Rolling 2026.3
- Role: Attacker machine
- IP: 192.168.246.129

## Network Design

All virtual machines are connected to VMnet2 using the subnet 192.168.246.0/24.

The Host-only configuration provides an isolated lab network for security monitoring and testing.

## Documentation

- [Virtual Machine Inventory](vm-inventory.md)
- [Network Configuration](network-configuration.md)
