
# Suricata IDS

## Overview

Suricata is used as the Network Intrusion Detection System (NIDS) in this Mini-SOC lab. It monitors network traffic and detects suspicious activities using predefined and custom detection rules.

## Environment

| Component | Configuration |
|---|---|
| Platform | Ubuntu Server 24.04.4 |
| Suricata Version | 7.0.3 |
| Host | sysadmin |
| Network Interface | ens33 |
| Protected Endpoint | 192.168.246.147 |
| Service Status | Active |
| Log Directory | `/var/log/suricata/` |
| EVE Output | `eve.json` |

## Detection Capabilities

Custom rules are configured to detect:

- TCP SYN port scanning.
- Possible SQL Injection attempts against DVWA.
- Possible Reflected XSS attempts against DVWA.

## Logging

Suricata generates JSON events through the EVE logging system.

The EVE output is enabled and configured to write to:

`/var/log/suricata/eve.json`

The observed event types include:

- Alert
- HTTP
- Anomaly

## Custom Rules

Custom detection rules are stored in:

`/var/lib/suricata/rules/local.rules`

See [configuration.md](configuration.md) for details.

## Role in the Mini-SOC

Suricata provides network-level detection. Its alerts complement Wazuh monitoring and support the security monitoring and response workflow.
