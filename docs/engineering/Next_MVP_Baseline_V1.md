# Divisha Business OS — Next-MVP Baseline V1.0

**Date:** 6 December 2026  
**Architecture authority:** Divisha V2.2  
**Status:** Architecture decisions approved; M00 acceptance pending  
**Milestone:** M00-08A

## 1. Purpose and scope

Transform the unfinished MVP into a secure, extensible, data-driven multi-tenant Business Operating System through incremental refactoring. Preserve useful working functionality and regression coverage. Existing tenants, users, business types, templates and layouts are demonstration fixtures, not commercial customer requirements. Do not implement speculative operational modules merely to demonstrate extensibility.

The V2.2 architecture contracts remain authoritative. This document records the approved delivery scope and baseline evidence, not a replacement architecture or proof of production readiness. Resolve material conflicts through approved architecture decision records before implementation.

## 2. Responsibilities

- Project owner: business stakeholder and final decision-maker; executes guided local changes and tests; approves architecture, milestones, commits, pushes, merges and releases.
- AI technical lead: architecture, product planning, development guidance, security review, acceptance criteria, source review and documentation.
- Read committed source directly from GitHub at the verified revision. Request local evidence only for local state, uncommitted changes or runtime checks unavailable through the connector.
- Explain changes in junior-developer-friendly terms. Work one logical milestone at a time, guiding one file at a time unless the owner approves a coordinated change.

## 3. Approved decision register

All ten decisions were approved by the project owner on 6 December 2026. These are delivery decisions; implementation status is separate.

| ID | Decision and rationale | Consequences and implementation status |
|---|---|---|
| AD-01 | Preserve Django 6.1.3 and Next.js 16.4.6; avoid framework rewrite or unnecessary upgrades. | Installed versions verified by owner; dependency security assessment pending. |
| AD-02 | PostgreSQL primary development and target production database; SQLite temporarily supported on PythonAnywhere Free. | Dual-engine regression tests; PostgreSQL-specific RLS tests on PostgreSQL. Full production security approval requires PostgreSQL and verified isolation. |
| AD-03 | Permit controlled reset of dummy data to avoid unnecessary legacy complexity. | Each destructive operation still requires explicit execution approval, backup and recovery plan. No reset performed in M00. |
| AD-04 | Retain modular monolith rather than microservices. | One Django deployment, shared relational database, explicit module ownership and service contracts. Existing structure is partial foundation; boundaries need verification. |
| AD-05 | Security Kernel and PostgreSQL RLS first. | M01 must verify trusted context, authorization, tenant-safe constraints and runtime database roles. RLS not yet verified or implemented in the baseline. |
| AD-06 | Lightweight Universal Feature Engine V1. | Website is the first real feature; registry, dependencies, activation and entitlement checks planned for M02. No billing automation or marketplace now. |
| AD-07 | Business-independent architecture. | Business profiles recommend defaults; they do not grant permissions or permanently restrict renderers. Refactoring planned. |
| AD-08 | Minimal versioned CMS. | Validated drafts, immutable revisions, publication pointer, conflict handling and rollback planned for M04. No drag-and-drop builder now. |
| AD-09 | Retain Django management panels initially. | Avoid premature full Next.js management dashboard; harden existing management paths. |
| AD-10 | Deliver Phase 1, then Phase 2, then Phase 3. | Follow M01–M06 sequence below; defer unrelated expansion. |

## 4. Technology baseline

| Component | Verified local version / configuration |
|---|---|
| Python | 3.12.3 |
| Django | 6.1.3 |
| Django Ninja | 1.8.0 |
| Psycopg | 3.3.9 |
| PostgreSQL server and client | 16.11 |
| SQLite | 3.45.1 |
| Node.js | 22.18.0 |
| npm | 11.6.4 |
| Next.js | 16.4.6 |
| React / React DOM | 19.3.1 |
| TypeScript | package.json range ^5.9.0; exact installed version not verified |
| Hosting | PythonAnywhere Free backend with SQLite; Vercel frontend (owner-reported configuration, runtime verification pending) |

Python dependency check reported no broken requirements. This is not a vulnerability scan. No framework upgrades are authorized by this baseline.

## 5. Source baseline

- Repository: https://github.com/RehhRaj/divisha-org
- Source branch: `feature/kernel-hardening-v22`
- Starting SHA: `5917cf8b2083f584e948f59d340721555b864d2e`
- GitHub branch HEAD verified through connector; local HEAD matched in owner terminal output.
- Working tree clean and `git diff --check` reported no errors before documentation changes.
- Active Next-MVP development branch: `feature/next-mvp-v1-2026-12-07`, created on 7 December 2026.
- Documentation checkpoint: `6fe784a`, inherited from `feature/kernel-hardening-v22`.

Recent source checkpoints: `1e4b297` environment hardening; `79247ee` validated domain configuration; `aa7cead` environment-driven domain resolution; `5455df1` regression tests; `5917cf8` unfinished milestone checkpoint.

## 6. Database strategy and security boundary

Use one application codebase with explicit engine-aware migrations where needed. Application authorization and tenant-scoped services are mandatory on both engines. PostgreSQL is the target for tenant-safe relational constraints, separate migration/runtime roles and transaction-scoped RLS. Verify policies with a non-owner runtime role without superuser or BYPASSRLS privileges, including missing-context and cross-tenant denial tests. Design a narrow public domain-resolution bootstrap and verify it separately.

SQLite has no PostgreSQL-style RLS or equivalent row-level locking. Passing SQLite tests does not establish equivalent isolation or concurrency guarantees. Hosted SQLite is a temporary demonstration environment, not an approved commercial private-data deployment. Do not silently bypass security requirements to maintain compatibility.

## 7. Baseline verification evidence

All runtime results below were reported by the project owner, not independently executed by the AI reviewer.

| Check | PostgreSQL | SQLite |
|---|---|---|
| Actual database engine | postgresql | sqlite |
| Django system check | No issues | No issues |
| Full regression suite | 79 tests, OK | 79 tests, OK |
| Test duration | 5.889 s | 3.010 s after synchronization |
| makemigrations --check --dry-run | No changes detected | No changes detected |
| websites migrations | 0001–0008 applied | 0001–0008 applied |
| migrate --plan | No planned operations | No planned operations |

SQLite initially had seven pending website migrations (0002–0008). They were subsequently applied; the owner reported no pending operations and a successful regression run. The original SQLite test run also passed 79 tests in 3.000 seconds using a temporary test database.

**Exception M00-EX01:** The owner confirmed that no pre-migration SQLite backup was taken. The technical lead accepted the local dummy-data baseline with this documented exception. Pre-change recovery evidence is unavailable; data preservation was not independently verified. This exception does not authorize future unbacked destructive changes. Take and verify backups before destructive operations or hosted schema changes. PostgreSQL was restored as the active local engine; final HEAD and clean Git status were confirmed.

## 8. M00 status at document preparation

| Task | Status |
|---|---|
| M00-01 Architecture approval | Complete |
| M00-02 GitHub baseline | Verified |
| M00-03 Local repository | Owner-reported PASS |
| M00-04 Technology versions | Owner-reported PASS |
| M00-05 PostgreSQL tests | Owner-reported PASS |
| M00-06 SQLite tests | Owner-reported PASS |
| M00-07 Migration consistency | Accepted with M00-EX01 |
| M00-08 Documentation | In progress |
| M00-09 Development branch | Pending |
| M00-10 Acceptance | Pending |

Frontend production build and hosted runtime checks remain unverified. Complete applicable baseline checks or explicitly document approved deferrals before M00 acceptance.

## 9. Phase 1 — Secure Next-MVP delivery sequence

| Milestone | Scope | Minimum acceptance evidence |
|---|---|---|
| M01 Secure Foundation | Environment security, trusted immutable context, capability and resource authorization, membership lifecycle, platform boundaries, audit, tenant-safe constraints, PostgreSQL roles and RLS. | Negative authorization and cross-tenant tests, direct database isolation tests under runtime role, regression tests on both engines, migration review. |
| M02 Universal Feature Engine | Reviewed code manifests, registry, dependencies, activation, entitlement, atomic and idempotent lifecycle; Website first. | Unknown feature/dependency rejection, disabled and unentitled access denial, atomic activation, safe deactivation, audit. |
| M03 Tenant Provisioning | Tenant lifecycle, owner membership, profile defaults, feature activation, website and platform-controlled domain reservation. | Atomic/idempotent provisioning, uniqueness, ownership and domain isolation tests. |
| M04 Versioned CMS | Structured validated content, draft concurrency, immutable published revisions, rollback, website/domain ownership. | Draft isolation, publish authorization, conflict rejection, rollback and revision integrity tests. |
| M05 Data-driven Frontend | Validated API contracts, business-independent renderer selection, configurable labels, reusable layouts, canonical and management URLs, safe error states. | Existing API compatibility, runtime validation, build/type checks and mobile/desktop smoke tests. |
| M06 Production Release | Security and dependency review, backup/restore, deployment verification, operational readiness and owner acceptance. | PostgreSQL production RLS verification, privileged account protection, regression/build/smoke checks, recovery evidence and separate release approval. |

Milestone-specific design, affected files, rollback and test plans require review before implementation. Preserve `/api/page/` compatibility unless a breaking change is explicitly approved.

## 10. Phase 2 — Fast-follow

Template catalog, reusable layout/theme/navigation choices, business-profile defaults, guided onboarding, structured management UI, verified external custom domains, media handling, multipage websites, caching, SEO and localization. Security-critical requirements are not postponed merely because a related user-facing feature is scheduled later.

## 11. Phase 3 — Future scale

Operational accounting, inventory, POS, school, facility and logistics modules; advanced organizational scopes, workflow/custom fields, billing automation, outbox and background processing, advanced reporting, AI, offline/mobile capabilities and service extraction. Implement only with concrete requirements and approved contracts. Preserve V2.2 provisions for legal entities, business units, scoped feature availability and multiple websites; exact delivery boundaries require review against the architecture contracts. Do not impose permanent one-site or one-business constraints.

## 12. Engineering workflow and change control

Follow `AGENTS.md`, `Development_Workflow_V2.md` and `Milestone_Acceptance_Checklist.md`. Inspect exact source; define scope, risks, affected files, acceptance and rollback; obtain approval; implement; run targeted and complete regression checks; review diff; reconcile documentation; obtain acceptance; commit and push only after approval. Merge and deployment require separate explicit approval.

Preserve existing tests unless an approved behavior change requires a justified expectation update. Do not expose secrets or run development tests against production databases. No destructive changes without specific approval and recovery preparation.

## 13. Release gates and outstanding risks

Before commercial release verify PostgreSQL runtime roles and RLS, tenant-safe relationships, public/private boundaries, membership revocation, platform access, privileged MFA, rate limiting, secure configuration, dependency and secret scans, audit integrity, backup restoration, provisioning, feature enforcement, CMS revision integrity, frontend build and target-environment smoke tests. Record actual evidence and unresolved findings. Local regression success is not production certification.

Outstanding: full source and migration assertion review, independent runtime verification, frontend build, hosted configuration and schema checks, RLS implementation, production database hosting, security assessment and recovery rehearsal.

## 14. Documentation authority and next action

- `docs/architecture/Divisha_V2.2/`: long-term architecture and mandatory contracts.
- `docs/engineering/Next_MVP_Baseline_V1.md`: approved delivery baseline and evidence.
- `docs/engineering/Master_Implementation_Backlog.md`: actionable tasks, dependencies, priorities and acceptance criteria prepared under M00-08B.
- `docs/architecture/Divisha_V2.2/06_Architecture_Addendum_and_Decisions.md`: historical architecture decisions and approved Next-MVP delivery amendments recorded under M00-08C.
- `docs/engineering/Engineering_Disclosure_Register.md`: engineering evidence, known limitations, accepted exceptions, pending verification and closure criteria.

Next: complete final documentation verification and the first documentation commit on `feature/next-mvp-v1-2026-12-07`, verify TypeScript and the frontend production build, review outstanding disclosures and obtain M00 acceptance. Then begin M01. No application source-code change, commit, push, database reset or deployment is authorized by this document alone.
