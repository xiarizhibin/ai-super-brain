---
id: SESSION-20261116-vortexa-japan-fix
status: reviewed
created_by: codex
created_at: 2026-11-16
project: vortexa-free-node
---

# Session Summary: Fix intermittent Japan egress

## Goal
Diagnose and fix intermittent connectivity for the Japan egress node while preserving the original Germany egress.

## Completed
- 20 TCP probes to the Vortexa port: 20/20 successful, proving the Vortexa ingress was stable.
- Initial Japan UUID test: 2/20 successful; fault isolated to a single public SOCKS5 upstream.
- Reordered and expanded the Japan upstream set using fresh Japan candidates.
- Added a local SOCKS5 failover relay inside app.py; Xray routes the Japan UUID through the local relay, while the original UUID remains direct.
- Restarted the server and reran the client tests.

## Evidence
- Japan UUID after fix: two independent 20-request runs, 20/20 success each; every successful trace returned Cloudflare `loc=JP` and `colo=NRT`.
- Japan UUID generate_204 returned 204.
- Original Germany UUID generate_204 returned 204 and retained the Germany egress.

## Root Cause
The original configuration used one public SOCKS5 upstream. Its TCP reachability and responsiveness were intermittent; Vortexa's public port and TLS/WS ingress were stable.

## Fix
The server now uses a local SOCKS5 failover relay with Japanese candidates 101.36.104.46:10808, 103.13.19.219:10808, and 139.162.78.109:1080. The Japan UUID is routed to this relay; the old UUID is routed direct.

## Limitations
The Japan upstreams are public proxies, so the relay includes failover but the upstream pool can change. If the pool expires, replace candidates and rerun E2E.

## Sensitive Information Check
- [x] Passwords, tokens, cookies, and private keys removed
- [x] Personal information and internal addresses removed
- [x] Logs redacted
