
# Test 01 — TCP SYN Port Scan Detection

## 1. Objective

Verify that Suricata detects a TCP SYN port scan targeting the DVWA server and that Wazuh generates the corresponding security alert.

## 2. Lab Environment

| Component | Role | IP Address |
|---|---|---|
| Kali Linux | Attacker | 192.168.246.129 |
| Ubuntu Server | Wazuh Manager / Suricata IDS | 192.168.246.146 |
| Ubuntu Server | Wazuh Agent / DVWA | 192.168.246.147 |

## 3. Test Description

A TCP SYN scan was performed from Kali Linux against the DVWA server to identify open ports and generate suspicious network traffic.

## 4. Test Execution

Command executed on Kali Linux:

```bash
sudo nmap -sS -Pn -p 1-1000 --min-rate 100 192.168.246.147
```

### Nmap Results

| Port | State | Service |
|---|---|---|
| 22/tcp | Open | SSH |
| 80/tcp | Open | HTTP |

The target host was successfully reached and scanned.

## 5. Suricata Detection

Suricata successfully detected the TCP SYN port scan.

| Field | Result |
|---|---|
| Signature | LOCAL Possible TCP SYN Port Scan |
| SID | 1000001 |
| Source IP | 192.168.246.129 |
| Destination IP | 192.168.246.147 |
| Timestamp | 2026-11-28 23:48:37 |

## 6. Wazuh Detection

Wazuh successfully collected and classified the Suricata event.

| Field | Result |
|---|---|
| Rule ID | 100100 |
| Alert Level | 10 |
| Description | Mini-SOC: TCP SYN port scan detected from 192.168.246.129 |
| Source IP | 192.168.246.129 |
| Destination IP | 192.168.246.147 |
| Timestamp | 2026-11-28 23:48:38 |

## 7. Detection Mapping

| Component | Identifier |
|---|---|
| Suricata SID | 1000001 |
| Wazuh Rule ID | 100100 |
| Wazuh Rule Level | 10 |

## 8. Evidence

### 8.1 Suricata Alert

![Suricata TCP SYN Port Scan Detection](../../screenshots/suricata/port-scanning.png)

### 8.2 Wazuh Alert

![Wazuh TCP SYN Port Scan Alert](../../screenshots/wazuh/port-scanning-alert.png)

## 9. Test Conclusion

The TCP SYN port scan was successfully detected by Suricata and the corresponding security event was collected and classified by Wazuh.

**Test Status: PASS**
