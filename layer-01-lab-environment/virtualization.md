# Virtualization Environment

## Hypervisor

| Parameter | Value |
|---|---|
| Hypervisor | VMware Workstation |
| Host Operating System | Windows 11 |
| Network Mode | Host-only |
| Virtual Network | VMnet2 |

## Virtual Machines

The lab consists of three virtual machines:

| VM | vCPU | RAM | Virtual Disk |
|---|---:|---:|---:|
| sysadmin | 2 | 2.8 GiB | 60 GB |
| agent | 1 | 1.9 GiB | 20 GB |
| kali | 1 | 1.9 GiB | 60 GB |

## Isolation

All three VMs are connected to the same Host-only network.

This setup provides an isolated environment for cybersecurity experiments and traffic monitoring.
