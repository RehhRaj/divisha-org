# Divisha Business OS — Master Implementation Backlog V1.0

**Date:** 6 December 2026

**Status:** Proposed task breakdown for approved Next-MVP delivery sequence; individual implementation scopes require approval.

**Authority:** Divisha V2.2 architecture contracts, Next_MVP_Baseline_V1.md, AGENTS.md, Development_Workflow_V2.md and Milestone_Acceptance_Checklist.md.

## 1. Scope and control

Repository: RehhRaj/divisha-org. Source baseline: feature/kernel-hardening-v22 at 5917cf8b2083f584e948f59d340721555b864d2e. Preserve Django 6.1.3, Django Ninja 1.8.0, Next.js 16.4.6 and modular monolith. PostgreSQL 16.11 is the primary local and target production database; SQLite is temporary demonstration compatibility, not equivalent production isolation. Existing data is dummy data; reset requires separate approval and recovery preparation.

Priority P0 = mandatory foundation/security; P1 = Next-MVP; P2 = fast-follow; P3 = demand-driven future. All M01–M06 tasks are planned, not implemented or authorized by this document. Existing partial functionality must be inspected before changes. Component names below identify likely ownership, not approved new file paths or schemas. Dependencies are task IDs; sequential rows within a milestone may be coordinated only with approval. Maintain one-file-at-a-time guidance unless the owner approves coordinated changes.

## 2. M00 — Baseline and documentation

| ID | Task | Status / acceptance evidence |
|---|---|---|
| M00-01 | Architecture decisions | Approved AD-01–AD-10 |
| M00-02 | Remote baseline | Exact SHA verified via GitHub |
| M00-03 | Local baseline | Owner reported matching SHA and clean tree before docs |
| M00-04 | Stack | Owner verified versions and pip check |
| M00-05 | PostgreSQL regression | Owner reported 79/79 |
| M00-06 | SQLite regression | Owner reported 79/79 |
| M00-07 | Migration consistency | Zero pending on both engines; M00-EX01 missing pre-migration SQLite backup |
| M00-08A | Baseline document | Created and reviewed; Markdown whitespace exception accepted |
| M00-08B | Backlog | Installed locally; full content reviewed on 7 December 2026; corrected replacement prepared; local verification pending |
| M00-08C | Architecture addendum | Approved decisions recorded; original V2.2 decisions preserved |
| M00-08D | Documentation consistency | Consolidated review completed on 7 December 2026; missing M03-03 and formatting corrections prepared; local verification and acceptance pending |
| M00-09 | Development branch | Approved branch feature/next-mvp-v1-2026-12-07 created from documentation checkpoint 6fe784a; Engineering Disclosure Register installed; final documentation commit pending |
| M00-10 | Acceptance | Verify frontend build/type checks, applicable baseline checks, final Git state and owner sign-off; explicitly approve any deferrals |

## 3. M01 — Secure Foundation (P0)

Depends on M00 acceptance. Likely components: config, kernel, tenancy, websites services/admin/views, migrations and tests. Contracts K01, K02, D01, O01, I01. No new operational business features.

| ID | Work item / component | Depends on | Acceptance and tests |
|---|---|---|---|
| M01-01 | Inventory environment and security settings; validate secrets, hosts, origins, HTTPS/proxy and cookie configuration | M00 | Invalid production configuration fails closed; local and hosted-demo configuration tested; no secrets logged |
| M01-02 | Trusted immutable request context and capability registry | 01 | Anonymous, inactive, unknown capability, forged context and unauthorized delegation denied |
| M01-03 | Membership lifecycle and tenant discovery independent of website.view | 02 | Revoked/inactive membership denied; valid feature-independent discovery; no cross-tenant enumeration |
| M01-04 | Resource and operation authorization with verified ownership | 02,03 | Wrong resource ID/type/tenant and unauthorized operation denied; scope before pagination; critical writes recheck permissions |
| M01-05 | Platform administration boundaries and service-only protected writes | 04 | Support cannot gain management access or mutate protected data; admin and direct endpoints tested; audit coverage |
| M01-06 | Login throttling, session and CSRF protection | 01,03 | Rate limits and CSRF rejection verified; revocation/session policy tested; privileged MFA tracked as mandatory release gate |
| M01-07 | Audit and request tracing | 04,05 | Actor, tenant, action, target type/ID and request ID recorded; unauthorized mutation denied; no secrets in logs |
| M01-08 | Classify global/tenant tables and design tenant-safe relationships | 04 | Reviewed ownership matrix, non-null tenant ownership where required, composite constraints and migration plan; invalid cross-tenant relationships rejected |
| M01-09 | PostgreSQL migration/runtime role separation | 08 | Runtime role non-owner, non-superuser, no BYPASSRLS; least privileges verified |
| M01-10 | Transaction-local tenant context and narrow public domain bootstrap | 08,09 | Parameterized context setup; missing context fails closed; connection reuse and exception cleanup tested; public lookup exposes published data only |
| M01-11 | PostgreSQL RLS policies and FORCE RLS where applicable | 09,10 | Direct SQL read/write isolation under runtime role; missing/wrong tenant context, inserts/updates/deletes and cross-tenant references denied; engine-aware migrations |
| M01-12 | Regression and boundary review | 01–11 | Both engines pass applicable tests; PG-only isolation tests actually run on PG; SQLite limitations documented; migration/recovery review |

## 4. M02 — Universal Feature Engine V1 (P1; authorization P0)

Depends on M01. Contracts F01, F02, K01. Website is the first real feature; no billing automation or marketplace.

| ID | Work item / component | Depends on | Acceptance and tests |
|---|---|---|---|
| M02-01 | Reviewed code manifest and registry | M01 | Stable keys, versions, capabilities, dependencies and configuration schema; reject duplicates, unknown keys and cycles |
| M02-02 | Tenant feature activation and entitlement persistence | 01 | Activation distinct from entitlement; tenant ownership constraints; disabled/expired access denied |
| M02-03 | Atomic idempotent activation/deactivation services | 02 | Dependency order, failure rollback, repeat calls, concurrency and dependent-feature deactivation tested; retain data |
| M02-04 | Integrate feature checks with kernel and Website services | 02,03 | Membership alone cannot bypass disabled/unentitled feature; unknown feature denied; public/private policy explicitly defined |
| M02-05 | Platform management and audit | 03,04 | Authorized management only; activation history and failure behavior verified |
| M02-06 | Regression and migration review | 01–05 | Both engines; PG isolation extended to new tenant-owned tables; existing website behavior preserved or approved migration documented |

## 5. M03 — Tenant Provisioning (P1)

Depends on M02. Contracts G01, G02, F02, I01. Platform-controlled subdomains first; external domain verification later.

| ID | Work item / component | Depends on | Acceptance and tests |
|---|---|---|---|
| M03-01 | Tenant lifecycle and profile metadata | M02 | Explicit lifecycle and suspension; country/timezone/currency validated; profile recommends rather than authorizes |
| M03-02 | Owner identity and membership assignment | 01 | No implicit elevation; duplicate and inactive identities handled; authorized owner assignment audited |
| M03-03 | Website/domain ownership and reservation design | 01 | Normalized unique domains, collision rejection, tenant-safe site association; no permanent one-site constraint; preserve existing URLs |
| M03-04 | Atomic idempotent provisioning service | 01–03 | Tenant, owner, entitlement, Website activation, initial draft using the approved existing content structure, and domain created consistently; injected failure rolls back; retry safe |
| M03-05 | Platform management workflow and demo seed safety | 04 | Authorized provisioning and suspension; explicit demo-only guard; no automatic production seed/reset; no hardcoded credentials |
| M03-06 | Regression and isolation review | 01–05 | Two tenants provisioned independently; duplicate domain and unauthorized access rejected; both engines tested |

### M03-M04 implementation boundary

M03 will provision the initial website using the approved existing
draft content structure. M04 will migrate this structure to the
versioned CMS through a reviewed migration plan.

M03 must not prematurely implement the complete versioned CMS.
The exact transitional schema requires approval during M03 design.

## 6. M04 — Versioned CMS (P1)

Depends on M03. Contracts A01, D01, G02. Minimal structured CMS; no arbitrary executable metadata or drag-and-drop builder.

| ID | Work item / component | Depends on | Acceptance and tests |
|---|---|---|---|
| M04-01 | Website draft/revision/publication ownership design and migration | M03 | Tenant-safe references; immutable revision history; migration from existing draft/published fields reviewed; no destructive change without approval |
| M04-02 | Versioned content schema and validation | 01 | Typed sections, labels, presentation, cards and contact; bounded inputs, safe HTTPS URLs, country-aware WhatsApp; invalid payload rejected before persistence |
| M04-03 | Authorized draft edit and preview | 02 | Optimistic concurrency conflict rejected; draft private; preview authorization; cross-tenant writes denied |
| M04-04 | Atomic publish and rollback | 03 | Immutable revision and publication pointer updated atomically; audit; rollback selects valid historical content without mutating history |
| M04-05 | Published-only API and domain resolution | 04 | Correct host/site/revision; no draft leakage; published presentation independent of mutable defaults; /api/page/ compatibility maintained unless approved |
| M04-06 | Django tenant management and regression | 03–05 | Edit/preview/publish/restore permissions and mobile usability; both engines and PG isolation verified |

## 7. M05 — Data-driven Frontend (P1)

Depends on M04. Contracts A01, P01, G02. Retain Next.js App Router and reviewed renderer registry.

| ID | Work item / component | Depends on | Acceptance and tests |
|---|---|---|---|
| M05-01 | Versioned typed API boundary and runtime validation | M04 | Invalid/unknown payloads handled safely; contract tests; no draft/private fields |
| M05-02 | Business-independent renderer selection | 01 | Reviewed renderer keys independent of business profile; safe fallback; no silent loss of supported content |
| M05-03 | Separate layout, theme, navigation and content labels | 02 | Reusable components; labels from validated published content; preserve current demo functionality; no business-specific core branching for profile defaults |
| M05-04 | Environment-driven canonical and management URLs | 01 | Local/production host handling, aliases and public management origin verified; no internal API origin exposed as login destination |
| M05-05 | Safe error states, accessibility and responsive UI | 02–04 | Missing site, invalid response and backend failure handled; keyboard navigation and mobile/desktop smoke checks |
| M05-06 | Build and compatibility review | 01–05 | Type/build checks, supported lint checks, API contract tests and representative demo smoke tests; no unapproved dependency upgrades |

## 8. M06 — Production Release (P0 release gates)

Depends on M01–M05. Separate deployment approval required. Hosted SQLite demonstration may be verified separately but cannot satisfy commercial release gates.

| ID | Work item / component | Depends on | Acceptance and tests |
|---|---|---|---|
| M06-01 | CI and repeatable verification | M05 | Both database regression jobs, PG role/RLS tests, frontend build, migration checks and reproducible evidence |
| M06-02 | Dependency and secret scanning | 01 | Findings reviewed and release-blocking risks resolved; no credentials committed |
| M06-03 | Privileged account protection and security review | M01–M05 | MFA for privileged accounts, session controls, rate limits, cross-tenant and platform boundaries verified independently where possible |
| M06-04 | PostgreSQL target hosting and deployment configuration | M01 | Actual runtime role, RLS, TLS, secrets, allowed hosts, CSRF, migration role and public routing verified; hosting upgrade requires owner approval |
| M06-05 | Backup, restore and rollback rehearsal | 04 | Verified recoverable backup; restoration tested in isolated environment; recovery procedure documented |
| M06-06 | Target runtime smoke and operational readiness | 01–05 | Provisioning, feature enforcement, CMS publish/rollback, frontend routes, logs and monitoring verified; no development tests against production |
| M06-07 | Owner release sign-off | 01–06 | Mandatory pre-release gates passed; separate merge and deployment approvals obtained; post-deployment verification completed before final production acceptance; unresolved mandatory security checks block commercial release |

### Mandatory release approval sequence

1. Complete pre-release security and regression verification.
2. Obtain explicit project-owner merge approval.
3. Obtain separate project-owner deployment approval.
4. Execute the approved production deployment.
5. Complete post-deployment smoke and security verification.
6. Obtain final production acceptance.

Approval of one gate does not automatically authorize the next gate.

## 9. Phase 2 — Fast-follow (P2)

All planned after Phase 1; security requirements remain mandatory when relevant. Each row requires design approval and regression/security tests before acceptance.

| ID | Scope / component | Dependency | Acceptance |
|---|---|---|---|
| P2-01 | Template catalog and reviewed renderer metadata | M05 | Catalog changes do not execute arbitrary code; compatible renderer selection |
| P2-02 | Business profile defaults and guided onboarding | M03,P2-01 | New profile can recommend existing Website feature/layout without kernel changes |
| P2-03 | Action First and Brand Editorial reusable layouts; theme/navigation choices | M05 | Independent compatible choices; mobile and desktop rendering verified |
| P2-04 | Structured tenant management UI | M04,P2-03 | Authorized validated editing without raw JSON requirement |
| P2-05 | External custom domain verification | M03 | Ownership proof, collision prevention, safe removal and routing |
| P2-06 | Media handling | M04 | Tenant ownership, file validation, safe serving and limits |
| P2-07 | Multipage websites and additional site management | M04 | Site/path ownership, unique routing and revision isolation |
| P2-08 | Tenant-scoped caching | M05 | Host/site/path/locale/revision keys; publish invalidation; no cross-tenant leakage |
| P2-09 | SEO and localization | M05 | Correct canonical, metadata, sitemap and locale behavior |

## 10. Phase 3 — Demand-driven expansion (P3)

Deferred, not implementation commitments. Dependencies: secure foundation, feature engine and approved domain-specific requirements. Each module must define ownership, permissions, transactions, validation, audit and tests before implementation.

| ID | Candidate | Acceptance direction |
|---|---|---|
| P3-01 | Legal entities, business units, branches and scoped availability | Tenant-safe organizational scope; resolve V2.2 delivery deferrals via ADR |
| P3-02 | Restaurant POS and inventory | Authorized transactions, stock integrity and audit |
| P3-03 | School admissions, timetable, fees and payroll | Student/staff privacy and domain-specific integrity |
| P3-04 | Facility work orders and stock | Scoped assignment, lifecycle and inventory consistency |
| P3-05 | Logistics and professional services | Approved workflows and resource ownership |
| P3-06 | Accounting, billing and entitlement automation | Financial integrity, Decimal/currency, numbering and idempotency |
| P3-07 | Advanced permissions, workflow and custom fields | Validated versioned metadata; no arbitrary code |
| P3-08 | Outbox, background processing and integrations | Tenant-scoped execution, deduplication and retries |
| P3-09 | Reporting, quotas and observability expansion | Authorized scoped reports and resource limits |
| P3-10 | AI, offline/mobile and service extraction | Measured need and separate architecture approval |

## 11. Milestone execution and evidence template

For each approved task record ID, objective, scope/exclusions, exact source SHA, affected files, architecture contracts, dependencies, security/database/API impact, migration and rollback plan, acceptance criteria, commands, actual test results, evidence source, unresolved risks and owner approval. Status progression: Proposed → Approved → In progress → Implemented → Verified → Accepted → Committed → Deployed → Production verified; Blocked when a dependency is missing. Never infer runtime success from source review.

Run targeted tests, full regression on applicable engines, migration checks, relevant frontend checks and Git diff review. PostgreSQL-only tests must not be reported as SQLite coverage. Preserve existing tests and /api/page/ unless approved changes require explicit updates. Rollback design must distinguish source revert from database recovery; do not assume migrations are reversible. No commit, push, merge, reset or deployment without approval.

## 12. Outstanding decisions and limitations

- M00-EX01: missing pre-migration local SQLite backup; accepted local dummy-data exception, not a production precedent.
- Frontend baseline build, hosted runtime checks, independent runtime/security verification and full migration assertion review remain outstanding.
- PostgreSQL hosting is required before commercial private-data release; current SQLite hosting is demonstration only.
- Exact schema, file paths, role model, MFA mechanism and CI provider details require milestone design review.
- V2.2 organizational scopes, scoped availability and multiple websites remain architecture provisions. Initial delivery boundaries are recorded in the M00-08C architecture addendum. Any deviation from mandatory contracts requires explicit approval before implementation.
- Task IDs, grouping and priority assignments are proposed engineering planning choices; they do not authorize implementation. Estimates are intentionally omitted until scope and dependencies are reviewed.
- Engineering evidence, known limitations, approved exceptions, pending verification and closure criteria are maintained in `docs/engineering/Engineering_Disclosure_Register.md`.

## 13. Next action

Next action: complete the first engineering documentation commit on feature/next-mvp-v1-2026-12-07, verify TypeScript and the frontend production build, review outstanding engineering disclosures and obtain final M00 sign-off before starting M01.
