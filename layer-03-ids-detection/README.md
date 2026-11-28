
# Layer 03 — IDS Detection

## 1. Overview

This layer focuses on network intrusion detection using Suricata IDS and Wazuh.

The objective is to identify suspicious network activities targeting the DVWA web server and generate security alerts for monitoring and analysis.

Three detection scenarios were implemented and tested:

- TCP SYN Port Scanning
- SQL Injection
- Reflected Cross-Site Scripting (XSS)

## 2. Lab Environment

| Component | Role | IP Address |
|---|---|---|
| Kali Linux | Attacker | 192.168.246.129 |
| Ubuntu Server | Wazuh Manager / Suricata IDS | 192.168.246.146 |
| Ubuntu Server | Wazuh Agent / DVWA | 192.168.246.147 |

## 3. Detection Architecture

The detection process follows this workflow:

1. Kali Linux generates test traffic targeting the DVWA server.
2. Suricata monitors network traffic and evaluates its detection rules.
3. Matching traffic generates alerts in Suricata EVE JSON logs.
4. Wazuh collects Suricata events.
5. Custom Wazuh rules classify the detected activities.
6. Security alerts become available for monitoring and investigation.

## 4. Custom Detection Rules

### Suricata Rules

Three custom signatures were created:

| SID | Detection |
|---|---|
| 1000001 | TCP SYN Port Scan |
| 1000002 | SQL Injection |
| 1000003 | Reflected XSS |

Configuration file: `suricata-rules/local.rules`

### Wazuh Rules

Three custom Wazuh rules were configured to classify the Suricata alerts:

| Wazuh Rule ID | Detection | Level |
|---|---|---:|
| 100100 | TCP SYN Port Scan | 10 |
| 100200 | SQL Injection | 10 |
| 100201 | Reflected XSS | 10 |

Configuration file: `wazuh-rules/local_rules.xml`

The custom rules use Wazuh's Suricata integration rule `86601` as their parent rule.

## 5. Detection Scenarios

The following scenarios were executed from Kali Linux against the DVWA server:

| Scenario | Source | Destination | Result |
|---|---|---|---|
| TCP SYN Port Scanning | 192.168.246.129 | 192.168.246.147 | Detected |
| SQL Injection | 192.168.246.129 | 192.168.246.147 | Detected |
| Reflected XSS | 192.168.246.129 | 192.168.246.147 | Detected |

All three scenarios generated Suricata alerts that were successfully collected and classified by Wazuh.

## 6. Detection Results

| Scenario | Suricata SID | Wazuh Rule ID |
|---|---:|---:|
| TCP SYN Port Scan | 1000001 | 100100 |
| SQL Injection | 1000002 | 100200 |
| Reflected XSS | 1000003 | 100201 |

These results validate the detection workflow from network traffic inspection to SIEM alert generation.

## 7. Repository Structure

```text
layer-03-ids-detection/
├── README.md
├── suricata-rules/
│   ├── README.md
│   └── local.rules
└── wazuh-rules/
    ├── README.md
    └── local_rules.xml
```

## 8. Limitations

The custom rules detect specific traffic patterns used in the tested scenarios.

- The TCP scan rule uses a threshold of 20 SYN packets within 10 seconds from one source.
- The SQL Injection and XSS rules match specific URI patterns.
- These signatures do not detect every possible variation of these attacks.
- This layer provides intrusion detection only. Blocking and automated responses are handled separately in Layer 05.

## 9. Next Layer

The next layer focuses on machine learning-based security analysis and the classification of security events.
