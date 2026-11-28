# Virtual Machine Inventory

## Lab Environment

The Mini-SOC lab consists of three virtual machines.

| VM | Operating System | Role | IP Address |
|---|---|---|---|
| sysadmin | Ubuntu Server 24.04.4 | Wazuh Manager and Suricata IDS | 192.168.246.146 |
| agent | Ubuntu Server 24.04.4 | Wazuh Agent and DVWA | 192.168.246.147 |
| kali | Kali Linux Rolling 2026.3 | Attacker machine | 192.168.246.129 |

## Network Interfaces

| VM | Interface | IPv4 Address |
|---|---|---|
| sysadmin | ens33 | 192.168.246.146/24 |
| agent | ens33 | 192.168.246.147/24 |
| kali | eth0 | 192.168.246.129/24 |

## Hardware Resources

| VM | vCPU | RAM | Virtual Disk |
|---|---:|---:|---:|
| sysadmin | 2 | 2.8 GiB | 60 GB |
| agent | 1 | 1.9 GiB | 20 GB |
| kali | 1 | 1.9 GiB | 60 GB |
