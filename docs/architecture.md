# Architecture and implementation status

This project follows the six layers in `architecture/architecture-3d.png`.

## Layer 1 — Lab environment
Isolated virtual network with Ubuntu Server, Kali Linux and Windows 11. Document VM inventory, virtual network mode, interface/IP plan and routing boundaries. Sanitize host-specific details before publication.

## Layer 2 — Collection and monitoring
Suricata network telemetry, Wazuh Agent system/web logs and Windows Sysmon events. Suricata EVE JSON and Linux Wazuh collection have been configured. Windows Sysmon integration remains to be completed or verified.

## Layer 3 — IDS detection
Suricata local signatures, Wazuh decoders, detection rules and alert correlation. SQLi/XSS detections and Wazuh rules `100200`/`100201` were validated. A fresh Nmap-to-Wazuh `100100` end-to-end test is not claimed.

## Layer 4 — Machine learning
Planned pipeline: CIC-IDS2017 plus lab data, Pandas preprocessing, Random Forest supervised classification, Isolation Forest anomaly detection and configurable decision engine. Record dataset provenance/licensing, feature selection, preprocessing, splits, class balance, metrics and model limitations.

## Layer 5 — IPS and response
Wazuh Active Response web/SSH block and unblock workflows were validated. Suricata inline NFQUEUE IPS, decision-based firewall actions and rollback remain planned. Implement inline mode as a separate controlled phase without disrupting the existing IDS baseline.

## Layer 6 — SIEM and visualization
Wazuh Dashboard and Indexer provide alert search/history. Wazuh services were active during validation. Streamlit visualization is planned.

## Intended end-to-end flow
Collection → IDS detection → ML analysis → decision engine → controlled response → SIEM/dashboard visualization.
