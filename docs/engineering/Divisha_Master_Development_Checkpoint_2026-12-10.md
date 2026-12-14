# Divisha Business OS — Master Development Checkpoint

**Date:** 10 December 2026 | **Status:** Engineering handover, not production approval

## 1. Executive summary and authority
Divisha is a universal, feature-driven multi-tenant Business OS, not a collection of separate restaurant, school or tour applications. The owner implements and learns incrementally; the assistant acts as Chief Architect, Chief Developer, Chief Security Officer and Technical Lead, providing guidance and reviewing evidence. The owner retains approval authority. Use Git, approved architecture documents, test evidence and this checkpoint rather than relying on chat memory. This checkpoint is a synthesis of prior conversation records and owner-supplied terminal evidence, not an independent repository or runtime audit. Reconcile any discrepancy against current source before editing.

**Resume at M01-01D.3.3G.2C.4-R6.2.** M00 accepted; M01 secure foundation in progress. Backend environment hardening and permanent tests committed; frontend hardening uncommitted. Security failure handling works in controlled scenarios; duplicate failure-path API attempts and approximately 12-second timeout remain open. Do not claim milestone completion or production readiness.

## 2. Repository and operating rules
- Repository: `RehhRaj/divisha-org`; active branch `feature/next-mvp-v1-2026-12-07`.
- Last reported local and remote tracking HEAD: `a074b28111290bfc23cec6e73d04cd8d6f83461c` — Add permanent environment configuration and transport security tests.
- Previous A+B checkpoint: `062f7c59ba76a91dad53c2e09dddd1bb56f5cb8c`.
- Main is production branch; feature branch is development. Tracking ref equality is not a fresh remote verification.
- Latest working tree (from frontend): ` M ../.vscode/settings.json`, ` M app/[[...slug]]/page.tsx`, `?? lib/`. Expected new files: `frontend/lib/environment.ts`, `frontend/lib/server-environment.ts`. Verify actual contents. Preserve unrelated VS Code changes; never stage or restore them accidentally.
- One logical change, one file at a time; explain why, show exact changes, review diff, test, report limitations, obtain explicit approval before commit/push/merge/deploy or destructive operations. Owner wants verified logical checkpoints pushed to feature branch. No dependency upgrades without approval.
- Never print secrets or commit .env, local DB, build caches or private notes. Use explicit paths when staging. Preserve rollback evidence. Do not use `git reset --hard`, `git clean`, blanket staging or overwrite unrelated work.

## 3. Architecture baseline V2.2
Modular monolith: Django 6.1.3 + Django Ninja 1.8, Next.js 16.4.6 App Router, React 19.3.1, TypeScript 5.9.3. PostgreSQL relational-first primary database; SQLite local/demo compatibility only, not production isolation equivalent. Local Python 3.12.3, PostgreSQL 16.11, SQLite 3.45.1; hosted PythonAnywhere Python 3.13; frontend Node 22.18.0/npm 11.6.4. Vercel frontend and PythonAnywhere hosted demo backend. No new framework or microservices migration approved.

Architecture principles: deny by default; immutable trusted tenant/actor/request context; authentication distinct from authorization; capability and resource-scoped authorization; no implicit delegation/elevation; tenant discovery before resource access; database constraints and PostgreSQL FORCE RLS with nonowner, nonsuperuser, no BYPASSRLS runtime role; transaction-local parameterized tenant context; narrowly controlled bootstrap; registry/contracts before persistence; validate before writes; protected transactional operations and audit; idempotency; tenant-scoped caching only; request IDs and observability; versioned validated CMS snapshots with draft/publish separation; independent layout/template selection; feature registry, entitlements, dependencies and lifecycle; metadata customization and reviewed extensions; shared services/domain events; incremental migration. Django management panels initially. Preserve existing functionality.

Contracts to reread: K01 trusted context/scoped authorization, K02 database enforcement, D01 protected writes/audit, O01 operations, I01 identity, G01/G02 ownership/domain, P01 privacy. AD-01–10 decisions must be reread in full, not reconstructed from this summary.

### Authoritative repository documents
Read `AGENTS.md` and all of these at current branch before substantial changes. Earlier review used SHA `19e9ce6cd58956b360d92fb768cab2cc91f6ce74`; some outputs were truncated, so this is not a substitute for full documents.

`docs/architecture/Divisha_V2.2/`:
- `01_Master_Architecture_V2.2.md`
- `02_Engineering_Constitution.md`
- `03_Architecture_Contracts.md`
- `04_Master_AI_Prompt_V2.2.md`
- `05_Implementation_Verification_Roadmap.md`
- `06_Architecture_Addendum_and_Decisions.md`

`docs/engineering/`:
- `Development_Workflow_V2.md`
- `Milestone_Acceptance_Checklist.md`
- `Next_MVP_Baseline_V1.md`
- `Master_Implementation_Backlog.md`
- `Engineering_Disclosure_Register.md`
- `Deferred_Work_Register.md`
- `M00_Baseline_Acceptance.md`

## 4. Product and deployment context
Platform divisha.org; business landings restau.divisha.org, edu.divisha.org; tenants jeetu-restau.divisha.org, teal-restau.divisha.org, timcy-tour.divisha.org. Demo restaurant/tour/school sites are product goals and have historical smoke evidence, but current availability must be verified. Future facility management, logistics, professional services and education modules are feature-driven, not hardcoded business silos. Existing draft/publish, favicon, storefront styles, menu, logo, hero, WhatsApp, cards and story images should be preserved. Tenant login `/panel/login/`, tenant panel `/panel/t/<tenant-slug>/`; platform admin separate. Public tenant data via `/api/page/?host=<hostname>`; tenant resolution backend-owned. Historical POS/demo routes may differ from current branch; inventory before assuming availability. Current tracked frontend inventory only catch-all page, root layout, site CSS, templates, package and TS config files (plus current untracked lib). Canonical alias hardcoding deferred to M05-04. Backend origin `https://gtbtax.pythonanywhere.com`; local `http://127.0.0.1:8000`. Hosted SQLite path `/home/gtbtax/divisha-data/db.sqlite3`; production-grade PostgreSQL hosting, backup/restore and RLS remain pending. Never expose secret values.

## 5. Milestone roadmap
| Milestone | Scope | State |
|---|---|---|
| M00 | Verified baseline | Accepted locally |
| M01 | Secure foundation | Active |
| M02 | Universal feature engine | Pending |
| M03 | Tenant provisioning | Pending |
| M04 | Versioned CMS | Pending |
| M05 | Data-driven frontend | Pending |
| M06 | Production release | Pending |

M01 backlog sequence (reconcile exact wording with master backlog): 01 environment/security settings; 02 context/capability; 03 membership/tenant discovery; 04 resource/operation; 05 admin/protected writes; 06 login/session/CSRF; 07 audit/tracing; 08 table classification/constraints; 09 DB roles; 10 transaction-local context; 11 RLS; 12 regression/boundary tests. Do not jump to feature engine before secure foundation acceptance.

M01-01 acceptance: invalid production configuration fails closed, local and hosted-demo configuration tested, no secrets logged. A environment validation; B HTTPS/proxy/cookies; C permanent backend tests; D frontend environment/request security; E dual-engine verification; F actual hosted-demo verification; G documentation/acceptance. A–C locally accepted; D active; E–G pending.

## 6. Completed backend work and evidence
Historical kernel work: immutable TenantContext, capability checks, resource authorization foundation, tenant-scoped website services with transactions/select_for_update and audit, resolve active tenant before published website. Historical 50 tests passed; not current suite size.

M00 owner-reported 79 tests each PostgreSQL and SQLite, TS and Next build passed. M00-EX01 seven local SQLite migrations without backup accepted local-only; do not generalize.

M01-01A+B `backend/config/settings.py`: required environment, strict 0/1 flags, bounded integers, domain/host/origin validation, secret minimum length/entropy heuristic, reject insecure prefix and whitespace, production hosts required, HTTPS hosted CSRF origins, platform domain and aliases, local domain/port/scheme, hosted SQLite absolute existing file, required hosted PG variables. DEBUG bound to local flag. Host-only session/CSRF cookies, Lax, path `/`, session HttpOnly, CSRF readable, secure hosted. SecurityMiddleware, request ID, session/common/CSRF/auth/messages/frame middleware. nosniff, same-origin referrer/COOP, frame DENY. Django redirect/HSTS disabled and forwarded headers untrusted pending verified edge configuration. Simulated deploy check W004/W008 expected, not silenced. Hosted existing main PA force HTTPS enabled by owner (HTTP302, HTTPS200); Vercel HTTP308/HSTS63072000. This is not feature branch hosted verification.

M01-01C `backend/config/test_settings.py`: 64 permanent tests (environment flags 6, secret 8, hosts 11, CSRF 14, platform domain 9, PG 3, SQLite 5, transport 8). Fresh subprocesses, synthetic env, no real DB for config tests; transport signed-cookie middleware harness, not actual DB session coverage. C.1 56 tests, C.2 8 transport and full 64, C.3 full PG143 (15.407s), SQLite143 (12.250s), vendor confirmed, checks/migrations clean, PG restored. Owner-reported, not independently executed. A temporary 30/30, B temporary 40/40 checks and 79 per engine at each stage. Repeated runs are not unique tests or coverage metrics.

Outstanding backend disclosures: C-R01 long test file (split later); C-R02 dedicated no-secret leakage assertion missing (address before M01-01 acceptance); C-R03 actual session tests M01-06; C-R04 redirect/HSTS policy pending; C-R05 actual hosted proxy unverified; C-R06 subprocess portability. Potential validation edge cases (not confirmed defects): empty env-list elements, trailing dot, IPv6 normalization, default CSRF ports, wildcard public suffix. Do not silently expand scope.

## 7. Frontend D implementation (uncommitted)
D.1 inventory: only original process.env consumer catch-all page; no tracked Next config, env examples or middleware; only MenuSearch client component observed. D.2 pure validator `frontend/lib/environment.ts` (253 lines reported): validateDjangoApiOrigin accepts explicit env object; strict DIVISHA_LOCAL 0/1; Vercel markers VERCEL=1 or nonempty VERCEL_ENV reject local override; NODE_ENV development defaults local; otherwise hosted HTTPS required. Reject missing, whitespace/control/backslash, credentials, path/query/fragment, malformed authority, percent authority, empty/zero port, invalid DNS labels; normalize URL.origin; HTTP only normalized localhost/127.0.0.1/[::1]. WHATWG noncanonical IPv4 aliases may normalize to allowed loopback; decide policy explicitly and test. Not a general SSRF allowlist. Actual Vercel env markers pending verification.

`frontend/lib/server-environment.ts` imports `server-only`, imports pure validator, exposes getDjangoApiOrigin reading DJANGO_API_ORIGIN, DIVISHA_LOCAL, NODE_ENV, VERCEL, VERCEL_ENV. No new dependency. Pure validator no process.env. Positive Next production build passed; temporary client route importing accessor failed build with explicit server-only diagnostic; route removed and positive build restored. Node standalone 3/3 origin checks passed; MODULE_TYPELESS_PACKAGE_JSON warning not reason to alter package.json. No npm upgrade. Stale .next generated route types caused TS error; moved cache to backup, next typegen and TS passed. VS Code TS refresh may still be needed; no tsconfig change.

`frontend/app/[[...slug]]/page.tsx`: server accessor import; GET /api/page/ with host query, randomUUID X-Request-ID, cache no-store, redirect error, AbortSignal.timeout(6000). Catch transport and JSON parse failures with fixed diagnostic category and request ID, no raw exception/body/URL. Status log only. 404 preserved; other non-ok unavailable. Typed result union success(page,origin,hostname), not_found, unavailable. Loader wrapped in React cache. generateMetadata returns normal title/description/canonical/favicon or unavailable title and noindex/nofollow; Page throws generic error for unavailable, notFound for missing. Configuration errors outside operational catch. JSON parsing is not schema validation. All temporary divisha_trace statements removed. Current code compiles/builds; typed result correction failed performance objective. Existing canonical logic and tenant login URL preserved. Source diff verified from owner output, not independently applied.

## 8. Runtime evidence and unresolved defect
Mock API Python stdlib ThreadingHTTPServer on 127.0.0.1:8765, frontend production mode 127.0.0.1:3101. Mock script `/tmp/divisha-api-runtime.bsOwRE/mock_api.py`; log same directory `mock-api.log`. Scenarios success, missing, failure, invalid-json, redirect, timeout (8s mock sleep), redirect target records hit. Synthetic marker `DIVISHA_SYNTHETIC_PRIVATE_MARKER_20261209` used in failure/invalid JSON. No real DB. Latest regression log `/tmp/divisha-regression.IqBVSQ/frontend.log`. Earlier logs `/tmp/divisha-frontend-runtime.faRUfD/frontend.log`, `/tmp/divisha-trace-runtime.6J2AbS/frontend-trace.log`. Temporary files may disappear after reboot; preserve sanitized evidence if needed.

| Scenario | HTTP | Latest seconds | Attempts | Security/functional | Single execution |
|---|---:|---:|---:|---|---|
| success | 200 | 0.293942 | 1 | PASS | PASS |
| missing | 404 | 0.087535 | 1 | PASS | PASS |
| failure | 500 | 0.132629 | 2 | PASS | FAIL |
| invalid-json | 500 | 0.134958 | 2 | PASS | FAIL |
| redirect | 500 | 0.103005 | 2 | PASS | FAIL |
| timeout | 500 | 12.042485 | 2 | timeout enforced per attempt | FAIL |
| connection refused | 500 | 0.078176 | 2 diagnostic IDs | PASS | FAIL |

First six total 10 calls vs target 6. Connection refusal has two frontend transport attempts, not two received backend requests (server stopped). Earlier timeout 12.047377s; typed results did not materially improve it. All curl exit codes 0 (transport success, not HTTP success). RT01–10 functional/security evidence: success content/title, 404, 500, JSON parse safety, redirect rejection, per-attempt timeout, refusal, marker absent HTML/logs, UUID correlation, redirect target never reached. RT06 end-to-end latency remains failed. Failure metadata title Website temporarily unavailable, robots noindex and noindex,nofollow both observed; duplicate robots tags noted. No claim of comprehensive security or absence of all leaks. Latest frontend logs show generic error digest 3495660413 and second distinct request ID after error. Mock logs show valid UUIDs and two timeout disconnects. Previous tracing showed Page enter, loader, metadata enter; on failure metadata enters again after generic error and starts second loader. Successful render shares one loader.

### R6.1 framework findings (latest attachment)
Installed `node_modules/next/dist/server/lib/dedupe-fetch.js`: custom options.signal directly invokes originalFetch, bypassing dedupe. Cache key includes headers except traceparent/tracestate; X-Request-ID therefore affects key. React.cache used for URL entries. `patch-fetch.js` line 1012 wraps global fetch with createDedupeFetch. `app-render.js` line 1286 getErrorRSCPayload; 1293 createMetadataComponents; 2541/2543 and 2603/2605 error payload and separate Node/Web Flight rendering under requestStore. These are source excerpts/grep evidence, not full function-body review. Exact cache lifecycle and conditions remain unverified. Do not equate dedupe bypass alone with proven root cause. Removing timeout or tracing is not approved.

### Failed approaches and alternatives
Original loader throwing errors: duplicate calls. Typed operational results with Page throwing and metadata fallback: still duplicate; fallback metadata improved. Temporary tracing removed; original pre-trace backup was accidentally instrumented too, so restore failed; full replacement corrected it. Preserve `/tmp/divisha-trace-backup.6zbw64/page.instrumented.tsx` as diagnostic evidence, not clean rollback. Reject global shared promises, cross-request caches, force-cache, timeout removal/reduction to mask issue, HTTP200 for failures, removing tenant metadata, patching node_modules. Route-level error.tsx candidate only; may still yield HTTP200 or metadata rerender, must test. Alternative candidate: React 19 metadata tags in Page (single data consumer), inspect root layout and verify head/SEO, favicon/canonical and error status; not approved implementation. Avoid endless speculative cycles: after bounded experiment, document risk and seek owner decision on safe deferral if no solution.

## 9. Exact next step — R6.2 (read-only)
Latest attachment repeats R6.1, not R6.2. Port 3101 still listening, 8765 stopped. Stop frontend with Ctrl+C in its terminal; verify ports. From frontend run:

```bash
ss -ltn | grep -E ':3101|:8765'
sed -n '1280,1385p' node_modules/next/dist/server/app-render/app-render.js
sed -n '2460,2640p' node_modules/next/dist/server/app-render/app-render.js
grep -nE 'ErrorBoundary|errorComponent|ErrorComponent' node_modules/next/dist/client/components/layout-router.js
sed -n '1,260p' node_modules/next/dist/client/components/error-boundary.js
cat app/layout.tsx
find app -maxdepth 3 -type f | sort
git status --short --branch
git diff --check
git log -1 --oneline
```
Expected ports no output; grep exit1 normal if no matches. Review exact error metadata conditions, status assignment, request store reuse and error boundary. Select one bounded experiment, one file, backup and test. Do not modify framework or install dependencies. Reverify source first if new chat. If route boundary tested, check HTTP status before accepting. Preserve dynamic metadata, request ID, no-store, timeout and redirect protection.

### Regression acceptance gate
Restart mock from preserved script (verify file exists); start frontend after build with `DIVISHA_LOCAL=1 DJANGO_API_ORIGIN=http://127.0.0.1:8765 npm run start -- --hostname 127.0.0.1 --port 3101` in separate terminal. Use fresh log directory. Build with same env and `npm run build`; `npx --no-install tsc --noEmit --incremental false`. One curl per scenario with Host `<scenario>.localhost:3101`, `--noproxy '*' --max-time 25`, save body, record status/time/exit. Count mock log before/after exact `scenario='<scenario>.localhost'`; ensure readable and distinguish grep error. Verify one attempt each, timeout ~6s plus reasonable overhead, success content/title/description/favicon/canonical, 404 and 500 semantics, marker absent from nonempty bodies/logs (grep exit1 not2), redirect target no hit, UUID correlation, no cross-tenant data, no shared persistent cache. Stop mock for refusal test, confirm port closed, count frontend diagnostic attempts; stop both afterward. Preserve logs. Test concurrent different hosts and repeat requests to ensure no stale or cross-tenant data if changing memoization. No production approval from mock tests.

## 10. Remaining M01-01 work
D.4 permanent frontend negative tests using Node built-in test runner/Node22 type stripping (candidate, no dependency), include invalid/missing origin, credentials, malformed ports/hosts, hosted HTTP, Vercel local override, loopback policy, no secret marker leakage; preserve server-only boundary test strategy. D.5 TS/build; D.6 real backend browser smoke (platform, business landing, tenants, login, favicon/metadata, unknown host); D.7 review and explicit checkpoint approval. E full PG and SQLite tests/check/migration dry-run, confirm vendors and restore PG; add backend sentinel no-leak assertion before final acceptance. F actual hosted-demo feature configuration verification (HTTPS, proxy, cookies, Vercel markers, no secret logs); do not deploy main without approval. G update engineering registers/acceptance checklist, record unresolved items, owner signoff. Then M01-02 onward.

## 11. Disclosure and deferred work register (handover synthesis)
This section consolidates conversation disclosures; it is not a replacement for repository registers or an exact verbatim transcription of every ID. Reconcile with ED-001–018 and DW-001–018 in repo.

| IDs | Disclosure / decision | State |
|---|---|---|
| D-ED01–09 | Pure validator, flag naming, loopback HTTP only, Vercel markers pending, server boundary initially convention, no general SSRF policy, independent runtime absent, VS Code preserved | mixed |
| D-ED10–19 | Stale generated types resolved; backup strategy; unexpected earlier test route origin unknown; VS Code refresh pending; local build flag; positive build, no dependency | mostly verified |
| D-ED20–24 | Negative client import build failed as expected; temporary route cleanup and positive build; misleading framework error wording | verified |
| D-ED25–40 | Targeted catches, fixed logs, schema validation deferred, mock strategy, synthetic marker, loopback and separate logs | scoped verification |
| D-ED41–55 | 404 and marker safety, redirect blocked, duplicate execution, 12s latency, tracing and typed result candidate | performance open |
| D-ED56–69 | Trace build, blank diff discrepancy, backup discrepancy, typed results, noindex fallback, config exceptions outside catch | correction tested, performance failed |
| D-ED70–81 | TS/build passed, separate logs, leading blank line, correction failed, 6/6 statuses, metadata/marker checks, shared cache rejected, refusal strategy | mixed |
| D-ED82–86 | Redirect/refusal verified, duplicate refusal attempts, RT checks scoped, framework investigation | performance open |
| D-ED87–93 | Signal bypass confirmed, headers key confirmed, error metadata creation confirmed, exact cache lifecycle pending, error boundary candidate, no framework edits, frontend still listening | R6.2 pending |

DW-001–012 include independent runtime, migration review, test assertions, RLS, tenant-safe constraints, role separation, hosted demo verification, dependency/secret scanning, MFA, PG hosting, backup restore and independent production review. DW-013–018 later product work; exact wording must be read from repo. No independent runtime, production review, or production deployment approval. Assistant's typed result performance correction failed; do not conceal it. User's latest attachment contains R6.1 only. Document created from conversation and attachment, not fresh GitHub audit. No source edits or commits performed by this handover.

## 12. New chat continuation prompt (copy in full)

> You are Chief Architect, Chief Developer, Chief Security Officer and Technical Lead for Divisha Business OS. I am owner and implementer. Read the attached Divisha_Master_Development_Checkpoint_2026-12-10.md and latest terminal evidence. Treat Git and approved repository architecture/engineering documents as authoritative. Reverify current branch, HEAD, working tree and relevant source; do not assume memory is complete. Repository RehhRaj/divisha-org, expected branch feature/next-mvp-v1-2026-12-07, expected HEAD a074b28111290bfc23cec6e73d04cd8d6f83461c. Preserve unrelated .vscode/settings.json and uncommitted frontend hardening. M00 accepted, M01-01A–C locally accepted, D active. Resume exactly R6.2 read-only error-rendering inspection, not from scratch. Latest evidence R6.1 confirms custom signal bypass and headers cache key, but exact error rendering cache lifecycle remains unverified. Typed result correction did not fix duplicate attempts or 12-second timeout. Security tests passed in scope, latency acceptance failed. Select a bounded safe experiment after inspection; preserve tenant isolation, dynamic metadata, HTTP status, timeout, tracing and no-store. No global cache, no node_modules patch, no dependency upgrade. Work one file at a time, explain changes in Roman Hindi with technical English, give exact commands and expected results, review evidence, disclose all blockers and decisions. No commit/push/merge/deploy/destructive action without my explicit approval. Do not repeat completed tests unless needed for regression. Continue D.4–D.7, E–G after resolving or explicitly accepting documented risk. Read AGENTS.md and architecture contracts. Start by stating verified current state and exact next step.

## 13. Handover procedure
Save this file in project files and optionally repository `docs/engineering/` after owner approval (do not stage with unrelated changes). Preserve latest sanitized test evidence separately. Start new chat inside divisha-saas Project, attach checkpoint and latest R6.1 output, paste continuation prompt. From repo root provide `git status --short --branch`, `git log -1 --oneline`, `git diff --stat`, `git diff --check`, `git ls-files --others --exclude-standard`; provide relevant diffs/source when requested, never .env contents. If GitHub access available, use read-only exact SHA inspection; uncommitted files require local evidence. No need to upload entire repository unless targeted source unavailable. Update checkpoint after each verified logical milestone.
