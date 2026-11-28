# Validation matrix

Record date, source, target, expected result, actual result, evidence filename and cleanup status for every test.

| Test | Expected evidence | Status |
|---|---|---|
| SQL Injection on authorized DVWA target | Suricata signature, Wazuh `100200`, block `100300`, unblock `100301` | Validated |
| Reflected XSS on authorized DVWA target | Suricata signature, Wazuh `100201`, web block/unblock | Validated |
| SSH brute force on authorized lab target | Wazuh detection, SSH block `100302`, unblock `100303` | Validated |
| Nmap reconnaissance | Suricata signature and Wazuh `100100` | Not confirmed in latest validation |
| Windows Sysmon telemetry | Sysmon event searchable in Wazuh | To verify |
| ML classification | Reproducible held-out evaluation metrics | Planned |
| ML anomaly detection | Documented anomaly scores and analyst review | Planned |
| NFQUEUE inline IPS | Controlled inline drop and rollback evidence | Planned |
| Streamlit dashboard | Correct event/model/response metrics | Planned |

A configuration file's presence is not proof of end-to-end functionality.
