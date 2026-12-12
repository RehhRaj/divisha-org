# Frontend test evidence — 2026-12-11

Source: owner terminal output in this session. No independent Next.js execution by report author. Latest automated run: `/tmp/divisha-runtime.G6W54g` on owner laptop; preserve before reboot/cleanup.

| Scenario | HTTP | Seconds | Result |
|---|---:|---:|---|
| success | 200 | .302 | PASS |
| missing | 404 | .068 | PASS |
| failure | 500 | .063 | PASS |
| invalid-json | 500 | .075 | PASS |
| invalid-contract | 500 | .057 | PASS |
| unsafe-url | 500 | .053 | PASS |
| redirect | 500 | .047 | PASS |
| timeout | 500 | 6.036 | PASS |

Runner checks one mock request per scenario, UUID validity and no synthetic private marker. Five repeated requests returned 200 (.037/.035/.042/.041/.029s). Five concurrent tenants alpha/beta/gamma/delta/epsilon returned 200 (.130/.143/.150/.157/.159s), own content and no other tested tenant marker. Connection refused returned 500 with one logged transport failure; recovery returned 200. Final runner printed `PASS: complete frontend runtime regression`. Manual prior connection refused 0.037136s and recovery 0.039713s. Manual timeout 6.040407s versus prior 12.087110s. No claim of complete security audit.

11/11 contract tests: valid landing, valid tenant, invalid root, invalid offerings, unsafe link, unsafe image, unknown landing type, local HTTP disabled by default, local HTTP allowed in explicit local mode, local URL credentials rejected, unsafe navigation rejected. TypeScript command completed and fresh production build succeeded; catchall dynamic, not-found static.

Initial missing runner, occupied port 8765 and use of sh instead of bash were resolved; runner intentionally refuses occupied ports. Owner used fuser to stop prior mock. Prefer identifying process and stopping owned terminal rather than indiscriminate port kill.

Pending: confirm cleanup ports, preserve actual logs, inspect unexpected root tests, verify exact local source, framework compatibility, real Django API/browser smoke, dual-engine and hosted acceptance. Automated run is accepted as local evidence only.
