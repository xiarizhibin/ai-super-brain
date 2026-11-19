---
id: SESSION-20261120-node-diagnosis-fix
status: reviewed
created_by: codex
created_at: 2026-11-20
project: vortexa-free-node
---

# Session Summary: Node connectivity diagnosis and repair

## Goal
Diagnose why the Japanese node could not reach the network and restore reliable connectivity.

## Root causes
1. Vortexa service #7061 was suspended due to a recurring payment-failure state. Panel showed Suspended and TCP timed out.
2. The user domain botgmail.new.tg is currently a CNAME to xiarizhibin.github.io; www.botgmail.new.tg is NXDOMAIN. It does not point to the node or panel.
3. The original Japanese route used one public SOCKS5 upstream and had intermittent failures.

## Fixes
- Renewed the free service through the billing panel and restarted the Pterodactyl server.
- Kept the original Germany UUID direct.
- Added a local failover relay for the Japan UUID with HTTP CONNECT candidates 140.238.32.108:3128 and 45.43.60.220:8080, plus SOCKS5 fallbacks.
- Uploaded and restarted the updated app.py.

## Evidence
- Before renewal: TCP 10/10 timeouts and panel status Suspended.
- After renewal/restart: Japanese UUID generate_204 returned 204.
- Final stability test: 20/20 real client requests returned Cloudflare loc=JP and colo=NRT.
- Original Germany UUID still returned generate_204=204 and Frankfurt/DE exit.
- Public DNS: botgmail.new.tg CNAME xiarizhibin.github.io; www.botgmail.new.tg NXDOMAIN.

## User-facing DNS guidance
To point the root domain at the node, replace the current CNAME with A botgmail.new.tg -> 45.13.236.245. Panel login should remain panel.vortexa.cloud unless custom-domain TLS is configured separately.

## Sensitive information check
- [x] Credentials, tokens, cookies, private keys removed
- [x] Personal information and internal addresses removed
- [x] Logs redacted
