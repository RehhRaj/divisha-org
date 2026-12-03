# Divisha Implementation and Verification Roadmap V2.2
**Incremental delivery; each patch independently reviewable.**

| Stage | Scope | Exit evidence |
|---|---|---|
| 0 | Freeze current baseline, inspect source, backups, existing demos | Commit hash, clean status, backend tests, frontend build, demo and publish smoke tests |
| 1 | V2.2 contracts and ADR review | Approved documents, threat model, test matrix |
| 2A | Kernel context and resource policies | Negative authorization tests, existing website regression |
| 2B | PostgreSQL roles, tenant constraints, RLS pilot | Raw SQL leak tests, pool reuse, migration/restore drill |
| 3A | Feature registry and lifecycle | Graph/version tests, concurrent activation, rollback, idempotency |
| 3B | Tenant feature selection and website integration | Entitlement, deactivation, navigation and direct API tests |
| 4 | Organization/location and minimal contacts | Scope tests, two-business reuse |
| 5 | Versioned CMS, routes, layouts, media | Existing data backfill, publish/rollback, upload security, browser tests |
| 6 | Catalog and inventory vertical slice | Restaurant + facility scenarios, movement reconciliation, concurrency |
| 7 | Procurement/sales/POS, HR/scheduling, accounting | Domain invariants, approval and financial reconciliation |
| 8 | Education, facility, logistics, tour extensions | Real domain acceptance scenarios, privacy and regulatory review |
| 9 | Commercial onboarding, subscriptions, metering, billing | Webhook dedup, entitlement lapse, export, recovery, load tests |
| 10 | Scale and integrations | Measured SLOs, incident drills, extraction ADR if justified |

CI, security, backups, observability and docs run throughout. Implement outbox, workflow and custom fields when first real slice requires them; do not build all generic engines first.

## Patch acceptance matrix
| Test | Required evidence |
|---|---|
| Applicability | `git apply --check` against exact base |
| Backend | `python manage.py check`; `python manage.py makemigrations --check --dry-run`; `python manage.py test` |
| PostgreSQL | Dedicated non-owner runtime role, missing/wrong context, raw SQL, FK and concurrent writes |
| Frontend | Lockfile install, typecheck, lint if configured, production build, browser smoke |
| Isolation | Two tenants, anonymous, wrong role, wrong branch, support expiry, export/cache/job tests |
| Lifecycle | Duplicate request, concurrent activation, dependency cycle/version, entitlement lapse, failed provisioning, safe disable |
| Data | Backfill counts, invariant checks, restore rehearsal, compatibility |
| Operations | Health, alert, logs, secret redaction, recovery evidence |

## Immediate source gap analysis (historical ZIP only)
Inspected `divisha-org-demo-3-sites.zip` files `backend/kernel/policy.py`, `models.py`, `middleware.py`, `backend/websites/services.py`, `backend/config/settings.py`. Existing frozen TenantContext has tenant_id, actor_id and request_id; `allowed` checks membership and capability, not resource scope. Existing `update_site` uses atomic transaction, tenant filter and row lock; audit captures actor/action/target/request. Settings allow PostgreSQL or SQLite; no RLS setup is established by these inspected files. Request middleware logs request ID/method/status. These are useful foundations, not proof of complete security. Demo patch and later local test edits may change baseline; current checkout not verified. No runtime tests executed for this documentation.

## Next action — capture current baseline safely
From project root, run:
```bash
git branch --show-current
git status --short
git log -5 --oneline
git rev-parse HEAD
```
If clean and committed, create a source archive:
```bash
git archive --format=zip --output=../divisha-current-source.zip HEAD
```
Inspect archive before sharing; tracked secrets, databases and private data must be excluded or sanitized. If uncommitted changes exist, do not discard them: review and commit intended changes or supply a sanitized diff separately. Do not upload `.env`, credentials, private DBs or customer data. `git archive` excludes uncommitted files by design.

Run local backend tests using existing configured PostgreSQL environment; run frontend build from frontend using repository lockfile. Share actual outputs, not passwords. Once baseline verified, create `feature/kernel-hardening-v22` from the verified branch, not blindly from main. First implementation patch targets context/policy contracts and negative tests, then RLS pilot. No production migration until staging verification and backup/restore plan.

## Release evidence record
For every patch record base SHA, files, migration IDs, command/environment, expected/actual result, pass/fail/blocked, known risks, reviewer and rollback. Application rollback does not automatically undo data migrations; use tested forward fix or restore plan. Separate architecture design, code conformance and production readiness assessments. No claimed score improvement without independent review.

## V2.2 delivery refinements (supersede conflicting stage details)
Stage 0: verify exact current commit and sanitized source, run existing tests and build. Stage 1: review frozen contracts, threat model and ADRs; independent review is pending, not a reason to invent more architecture. Stage 2A/2B: kernel and PostgreSQL isolation pilot, including same-tenant resource scope and runtime-role tests. Stage 3: tenant feature engine first; reserve scoped availability contract, implement scope only with real organizational slice. Stage 4: default legal entity/business unit backfill, organization scope and minimal contacts. Stage 5: multi-site CMS migration preserving existing domains and publish behavior. Stage 6 onward: implement numbering, effective dates, state transitions, integrations, reports and workflows alongside real business slices. Identity revocation, privacy, accessibility, quotas and operational controls are continuous release requirements. AI, offline, microservices and advanced analytics deferred until justified.

| Additional gate | Evidence |
|---|---|
| Organization | Wrong-entity access denied; default backfill reconciled |
| Multi-site | Existing URL regression, domain uniqueness, site cache isolation |
| Transactions | Concurrent numbering, invalid transition, historical rule snapshot |
| Identity | Revoked membership/session, invitation replay, privileged MFA before commercial release |
| Integration | Signed webhook replay, timeout and reconciliation |
| Reports | Scoped aggregation/export, quota and cancellation |
| UI/privacy | Accessibility checks, classification and retention review |

First patch remains kernel hardening, named `divisha-v22-01-kernel-hardening.patch`; exact scope depends on source audit. No patch generated by this documentation release. Historical ZIP observations above are not current checkout evidence.
