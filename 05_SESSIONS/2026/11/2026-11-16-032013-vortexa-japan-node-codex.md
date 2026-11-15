---
id: SESSION-20261116-vortexa-japan-node
status: reviewed
created_by: codex
action_date: 2026-11-16
project: vortexa-free-node
---

# Session Summary: Add Japan egress node

## Goal
Add a Japan egress node to the existing Vortexa Xray service without breaking the existing Germany egress.

## Completed
- Inspected the Vortexa free and premium flows; free tier is one active allocation per account and no location selector was exposed.
- Confirmed the existing panel allocation is one TCP port.
- Found and verified a Japanese SOCKS5 upstream candidate from a public proxy listing.
- Updated the server app to keep the original UUID routed directly and add a second UUID routed through the Japanese SOCKS5 outbound.
- Uploaded the updated app.py and restarted the active panel server.
- Generated a Japan subscription URI and QR artifact.

## Key Decisions
- Used two VLESS UUIDs on the same inbound port, routing by client email tag: original client remains direct; new client routes through the Japan SOCKS5 outbound.
- Kept the existing TLS certificate and WebSocket path.

## Evidence
- Original UUID: E2E generate_204 returned 204; exit was Germany (AS58087).
- Japan UUID: E2E generate_204 returned 204; Cloudflare trace returned colo=NRT and loc=JP.
- Panel server was restarted and the updated app uploaded successfully.

## Open Questions
- The Japan upstream is a public SOCKS5 endpoint and may change availability; it should be re-tested periodically.

## Next Steps
- If the Japan upstream stops responding, replace only the SOCKS address in app.py, restart the panel server, and rerun the E2E test.

## Sensitive Information Check
- [x] Passwords, tokens, cookies, and private keys removed
- [x] Personal information and internal addresses removed
- [x] Logs redacted
