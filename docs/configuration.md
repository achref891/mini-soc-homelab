# Configuration publication guide

Publish sanitized examples, not blind copies of live VM configurations.

## Wazuh
Review rules, decoders and Active Response scripts for credentials, internal identifiers, environment-specific paths and IP addresses. Prefer minimal examples and documented placeholders over a full live `ossec.conf`.

## Suricata
Review HOME_NET, interface names, rule paths and output destinations. Publish only the relevant sanitized configuration snippets and local rules unless the full configuration has been audited.

## Secrets
Never commit passwords, API keys, tokens or private keys. Use placeholders and environment variables.
