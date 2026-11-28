# Wazuh Agent

## Overview

Wazuh Agent is installed on the Ubuntu endpoint to collect system events and forward security data to the Wazuh Manager.

## Environment

| Parameter | Value |
|---|---|
| Operating System | Ubuntu Server 24.04.4 |
| Wazuh Version | 4.14.10 |
| Agent IP | 192.168.246.147 |
| Manager IP | 192.168.246.146 |
| Communication Port | 1514/TCP |
| Service Status | Active |

## Data Collection

The agent collects:

- System journal events through journald.
- Authentication events from auth.log.
- Package management events from dpkg.log.
- Active Response events.
- Disk usage information.
- Listening network ports.
- Recent login history.

## Documentation

- [Agent Configuration](configuration.md)
