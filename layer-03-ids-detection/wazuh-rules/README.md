# Wazuh Custom Detection Rules

## Overview

This directory contains custom Wazuh rules developed for the Mini-SOC Homelab.

These rules process Suricata alerts and generate specific security alerts for three detection scenarios:

- TCP SYN Port Scanning
- SQL Injection
- Reflected Cross-Site Scripting (XSS)

## Detection Rules

| Rule ID | Level | Detection | Groups |
|---|---:|---|---|
| 100100 | 10 | TCP SYN Port Scan | port_scan |
| 100200 | 10 | SQL Injection | web_attack, sqli |
| 100201 | 10 | Reflected XSS | web_attack, xss |

## Rule Correlation

The custom rules use Suricata's Wazuh integration rule `86601` as their parent rule.

Each custom rule matches the `alert.signature` field to identify a specific Suricata signature.

| Suricata SID | Suricata Signature | Wazuh Rule ID |
|---|---|---|
| 1000001 | LOCAL Possible TCP SYN Port Scan | 100100 |
| 1000002 | LOCAL Possible SQL Injection - DVWA | 100200 |
| 1000003 | LOCAL Possible Reflected XSS - DVWA | 100201 |

## Alert Levels

All three custom rules use Wazuh alert level 10.

The generated descriptions include the source IP address using the `$(src_ip)` field.

## Configuration

The active Wazuh rules are configured on the Wazuh Manager in:

`/var/ossec/etc/rules/local_rules.xml`

The `local_rules.xml` file included in this directory contains the three custom rules documented in this project.

## Validation

All three custom rules were tested in the Mini-SOC Homelab.

Wazuh successfully generated the corresponding alerts after receiving Suricata events.

## Notes

These rules depend on the Suricata integration and parent rule `86601`.

They provide specific alert classification for the tested detection scenarios.
