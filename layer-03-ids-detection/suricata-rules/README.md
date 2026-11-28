# Suricata Custom Detection Rules

## Overview

This directory contains custom Suricata signatures developed for the Mini-SOC Homelab.

The rules monitor traffic targeting the DVWA web server (`192.168.246.147`) and detect three specific activities:

- TCP SYN port scanning
- SQL injection attempts
- Reflected XSS attempts

## Detection Rules

| SID | Signature | Description |
|---|---|---|
| 1000001 | LOCAL Possible TCP SYN Port Scan | Detects repeated TCP SYN packets from the same source. |
| 1000002 | LOCAL Possible SQL Injection - DVWA | Detects a specific SQL injection pattern in the HTTP URI. |
| 1000003 | LOCAL Possible Reflected XSS - DVWA | Detects a script tag pattern in the HTTP URI. |

## Rule Details

### 1. TCP SYN Port Scan

- SID: `1000001`
- Protocol: TCP
- Detection threshold: 20 packets
- Time window: 10 seconds
- Tracking: Source IP
- Classification: `attempted-recon`

The rule identifies repeated TCP SYN packets targeting the DVWA server.

### 2. SQL Injection

- SID: `1000002`
- Protocol: HTTP
- HTTP buffer: `http.uri.raw`
- Detection pattern: `%27+OR+%271%27%3D%271%27`

The rule identifies a specific SQL injection pattern in HTTP requests sent to the DVWA web server.

### 3. Reflected XSS

- SID: `1000003`
- Protocol: HTTP
- HTTP buffer: `http.uri.raw`
- Detection pattern: `%3Cscript%3E`

The rule identifies a URL-encoded script tag pattern in HTTP requests sent to the DVWA web server.

## Configuration

The custom rules are stored in:

`/var/lib/suricata/rules/local.rules`

They are loaded through the Suricata configuration file:

`/etc/suricata/suricata.yaml`

The `local.rules` file is included under `rule-files`.

## Validation

All three signatures were tested in the Mini-SOC Homelab.

Suricata generated alerts for the following scenarios:

- TCP SYN port scanning from Kali Linux.
- SQL injection testing against DVWA.
- Reflected XSS testing against DVWA.

The resulting Suricata events were also collected by Wazuh.

## Notes

These signatures are pattern-based detection rules. They cover the tested traffic patterns and do not provide comprehensive detection of every possible port scan, SQL injection, or XSS technique.
