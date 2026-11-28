# Wazuh Agent Configuration

## Manager Connection

| Parameter | Value |
|---|---|
| Manager Address | 192.168.246.146 |
| Port | 1514 |
| Protocol | TCP |

## Collected Data Sources

| Source | Format | Purpose |
|---|---|---|
| df -P | command | Disk usage monitoring |
| netstat | full_command | Listening ports monitoring |
| last -n 20 | full_command | Recent login history |
| journald | journald | System journal collection |
| active-responses.log | syslog | Active Response event collection |
| /var/log/dpkg.log | syslog | Package management events |
| /var/log/auth.log | syslog | Authentication events |

## Collection Frequency

The following commands are configured with a 360-second interval:

- Disk usage (`df -P`)
- Listening ports (`netstat`)
- Recent login history (`last -n 20`)

The journald and syslog sources are configured without an explicit frequency in the inspected configuration.

## Service Verification

The Wazuh Agent service was verified as active.

Version: 4.14.10
