
# Test 02 — SQL Injection Detection

## 1. Objective

Verify that Suricata detects a SQL Injection attempt against the DVWA web application and that Wazuh collects and classifies the corresponding security event.

## 2. Lab Environment

| Component | Role | IP Address |
|---|---|---|
| Kali Linux | Attacker | 192.168.246.129 |
| Ubuntu Server | Wazuh Manager / Suricata IDS | 192.168.246.146 |
| Ubuntu Server | Wazuh Agent / DVWA | 192.168.246.147 |

## 3. Test Description

A SQL Injection payload was submitted through the DVWA SQL Injection page to test whether the application was vulnerable and whether the IDS could detect the request.

## 4. Test Execution

The following payload was submitted in the DVWA input field:

```text
1' OR '1'='1
```

### Application Results

DVWA returned database records after the payload was submitted. This demonstrates that the SQL Injection test was successful.

## 5. Suricata Detection

Suricata detected the HTTP request containing the SQL Injection pattern.

| Field | Result |
|---|---|
| Signature | LOCAL Possible SQL Injection - DVWA |
| SID | 1000002 |
| Source IP | 192.168.246.129 |
| Destination IP | 192.168.246.147 |

## 6. Wazuh Detection

Wazuh successfully collected and classified the Suricata event.

| Field | Result |
|---|---|
| Rule ID | 100200 |
| Alert Level | 10 |
| Description | Mini-SOC: SQL Injection detected from 192.168.246.129 |
| Source IP | 192.168.246.129 |
| Destination IP | 192.168.246.147 |
| Timestamp | 2026-11-29 00:04:32 |

## 7. Detection Mapping

| Component | Identifier |
|---|---|
| Suricata SID | 1000002 |
| Wazuh Rule ID | 100200 |
| Wazuh Rule Level | 10 |

## 8. Evidence

### 8.1 Suricata Alert

![Suricata SQL Injection Detection](../../screenshots/suricata/sql-injection.png)

### 8.2 Wazuh Alert

![Wazuh SQL Injection Alert](../../screenshots/wazuh/sql-injection-alert.png)

## 9. Test Conclusion

The SQL Injection request was successfully detected by Suricata. Wazuh collected the event and generated the corresponding custom security alert.

**Test Status: PASS**
