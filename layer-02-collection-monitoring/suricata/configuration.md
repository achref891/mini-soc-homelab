
# Suricata Configuration

## 1. Network Monitoring

| Parameter | Value |
|---|---|
| Configuration File | `/etc/suricata/suricata.yaml` |
| Capture Mode | AF_PACKET |
| Network Interface | `ens33` |
| Protected Endpoint | `192.168.246.147` |

## 2. Logging Configuration

| Parameter | Value |
|---|---|
| Default Log Directory | `/var/log/suricata/` |
| EVE Logging | Enabled |
| Output File | `eve.json` |
| File Type | Regular |
| Observed Event Types | Alert, HTTP, Anomaly |

## 3. Rule Configuration

The default rule directory is:

`/var/lib/suricata/rules`

The configuration loads:

- `suricata.rules`
- `local.rules`

Custom rules are defined in `local.rules`.

| SID | Rule Name | Description |
|---|---|---|
| 1000001 | TCP SYN Port Scan | Detects 20 or more SYN packets within 10 seconds from one source |
| 1000002 | Possible SQL Injection | Detects a specific URL-encoded SQL injection pattern |
| 1000003 | Possible Reflected XSS | Detects a URL-encoded `<script>` pattern |

## 4. Service Verification

Check the Suricata service:

```bash
sudo systemctl status suricata
```

Check the installed version:

```bash
suricata --build-info
```

Inspect EVE events:

```bash
sudo tail -f /var/log/suricata/eve.json
```

Inspect custom rules:

```bash
sudo cat /var/lib/suricata/rules/local.rules
```
