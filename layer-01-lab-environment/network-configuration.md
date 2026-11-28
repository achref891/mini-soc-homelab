# Network Configuration

## VMware Network

The lab uses a dedicated VMware Host-only network.

| Parameter | Configuration |
|---|---|
| Virtual Network | VMnet2 |
| Network Type | Host-only |
| Subnet | 192.168.246.0/24 |
| Subnet Mask | 255.255.255.0 |
| DHCP | Enabled |
| Host Virtual Adapter | Connected |

## IP Address Allocation

| Machine | Interface | IP Address |
|---|---|---|
| sysadmin | ens33 | 192.168.246.146 |
| agent | ens33 | 192.168.246.147 |
| kali | eth0 | 192.168.246.129 |

## Routing

All three machines have a directly connected route to:

192.168.246.0/24

No default gateway was displayed in the collected `ip route` outputs.

## Network Purpose

The Host-only network provides an isolated environment for security testing and monitoring between the attacker, monitoring server, and endpoint.
