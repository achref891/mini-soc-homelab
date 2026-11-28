
# Test 03 — Reflected XSS Detection

## 1. Objective

Verify that Suricata detects a Reflected Cross-Site Scripting (XSS) attempt against the DVWA web application and that Wazuh generates the corresponding security alert.

## 2. Lab Environment

| Component | Role | IP Address |
|---|---|---|
| Kali Linux | Attacker | 192.168.246.129 |
| Ubuntu Server | Wazuh Manager / Suricata IDS | 192.168.246.146 |
| Ubuntu Server | Wazuh Agent / DVWA | 192.168.246.147 |

## 3. Test Description

A JavaScript payload was submitted through the DVWA Reflected XSS page to test whether the application was vulnerable and whether Suricata could detect the HTTP request.

## 4. Test Execution

The following payload was submitted in the DVWA input field:

```html
<script>alert(1)</script>
```

### Application Results

The browser displayed a JavaScript alert containing the value `1`.

This confirms that the submitted JavaScript payload was executed by the DVWA application.

## 5. Suricata Detection

Suricata successfully detected the HTTP request containing the XSS payload.

| Field | Result |
|---|---|
| Signature | LOCAL Possible Reflected XSS - DVWA |
| SID | 1000003 |
| Source IP | 192.168.246.129 |
| Destination IP | 192.168.246.147 |

## 6. Wazuh Detection

Wazuh successfully collected and classified the Suricata event.

| Field | Result |
|---|---|
| Rule ID | 100201 |
| Alert Level | 10 |
| Description | Mini-SOC: Reflected XSS detected from 192.168.246.129 |
| Source IP | 192.168.246.129 |
| Destination IP | 192.168.246.147 |
| Timestamp | 2026-11-29 00:15:05 |
| HTTP Status | 200 |

## 7. Detection Mapping

| Component | Identifier |
|---|---|
| Suricata SID | 1000003 |
| Wazuh Rule ID | 100201 |
| Wazuh Rule Level | 10 |

## 8. Evidence

### 8.1 Suricata Alert

![Suricata Reflected XSS Detection](../../screenshots/suricata/reflected-xss.png)

### 8.2 Wazuh Alert

![Wazuh Reflected XSS Alert](../../screenshots/wazuh/reflected-xss-alert.png)

## 9. Test Conclusion

The Reflected XSS payload was successfully executed by DVWA and detected by Suricata. Wazuh collected the event and generated the corresponding custom security alert.

**Test Status: PASS**
