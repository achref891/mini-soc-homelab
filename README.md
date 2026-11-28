# Intelligent Mini-SOC — IDS, Machine Learning, IPS & SIEM

A layered, isolated cybersecurity lab for network and endpoint telemetry collection, intrusion detection, machine-learning-assisted analysis, automated prevention, and SIEM visualization.

> **Development status:** This repository is actively being built. SQL Injection and reflected XSS detection, Wazuh alerting, and web/SSH Active Response workflows have been validated in the lab. The ML pipeline, Windows Sysmon integration, Suricata NFQUEUE inline IPS, and Streamlit dashboard are planned or still require validation. A folder in this repository does not imply that a feature is implemented.

## Architecture

![Mini-SOC 3D layered architecture](architecture/architecture-3d.png)

The repository follows the six layers of the architecture:

| Layer | Scope | Status |
|---|---|---|
| 1 — Lab environment | Isolated virtual network, Ubuntu, Kali Linux, Windows 11 | Partially documented |
| 2 — Collection & monitoring | Suricata, Wazuh Agent, Sysmon | Suricata and Linux collection operational; Sysmon integration to verify/complete |
| 3 — IDS detection | Suricata rules, Wazuh rules and decoders | SQLi/XSS detections validated; Nmap end-to-end workflow not confirmed in latest validation |
| 4 — Machine learning | Dataset, preprocessing, Random Forest, Isolation Forest, decision engine | Planned |
| 5 — IPS & response | Active Response, firewall, NFQUEUE, TTL and rollback | Web/SSH Active Response validated; NFQUEUE inline IPS planned |
| 6 — SIEM & visualization | Wazuh Dashboard/Indexer, Streamlit | Wazuh stack operational; Streamlit planned |

## Validated capabilities

- Suricata detection of SQL Injection and reflected XSS against the authorized DVWA lab target.
- Wazuh detection rules `100200` (SQL Injection) and `100201` (reflected XSS).
- Web Active Response block/unblock events `100300` and `100301`.
- SSH brute-force Active Response block/unblock events `100302` and `100303`.
- Collection of Active Response logs by Wazuh.

See [`docs/validation.md`](docs/validation.md) for the validation matrix and evidence requirements.

## Repository layout

```text
mini-soc-homelab/
├── README.md
├── CONTRIBUTING.md
├── .gitignore
├── architecture/
├── layer-01-lab-environment/
├── layer-02-collection-monitoring/
├── layer-03-ids-detection/
├── layer-04-machine-learning/
├── layer-05-ips-response/
├── layer-06-siem-visualization/
├── tests/
├── screenshots/
└── docs/
```

## Technology stack

- Wazuh Manager, Agent, Indexer and Dashboard
- Suricata IDS
- Linux system and web telemetry
- Python Active Response and Linux firewall rules
- Planned: Sysmon, Pandas, scikit-learn, Random Forest, Isolation Forest, NFQUEUE and Streamlit

## Development roadmap

1. Complete lab inventory and network topology documentation.
2. Complete/verify Windows 11 Sysmon and Wazuh telemetry.
3. Build the ML dataset and preprocessing pipeline.
4. Train and evaluate Random Forest and Isolation Forest.
5. Integrate predictions with a configurable decision engine and Wazuh.
6. Implement and validate Suricata inline IPS/NFQUEUE separately from the working IDS baseline.
7. Build the Streamlit dashboard and complete end-to-end tests.

## Security and data hygiene

- Never commit passwords, API keys, tokens, private keys, or credentials.
- Do not commit raw `eve.json`, `alerts.json`, archives, packet captures, or full system logs.
- Review and sanitize configuration files before publishing; use placeholders for environment-specific values.
- Check dataset licensing and size before adding datasets.
- Keep the lab isolated and run simulations only against systems you own or are authorized to test.

## Documentation

- [Architecture and status](docs/architecture.md)
- [Installation](docs/installation.md)
- [Configuration](docs/configuration.md)
- [Validation](docs/validation.md)
- [Troubleshooting](docs/troubleshooting.md)

No license is included yet. Choose an appropriate license before adding one.
