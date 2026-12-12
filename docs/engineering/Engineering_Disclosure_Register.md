# Divisha Business OS — Engineering Disclosure Register V1.0

**Opened:** 7 December 2026

**Authority:** Divisha V2.2 and approved Next-MVP delivery decisions

**Status:** Initial register; M00 final acceptance pending

## 1. Purpose and governance

Maintain an auditable distinction between verified facts, owner-reported runtime evidence, proposed decisions, accepted exceptions and unresolved risks. This register supplements, not replaces, architecture contracts, the implementation backlog and milestone acceptance evidence. It is not a security certification.

The project owner approves material decisions, exceptions, commits, pushes, merges, destructive operations and deployments. The technical lead proposes changes, reviews evidence and records limitations. Never record credentials or private customer data here.

## 2. Source and development checkpoint

- Repository: RehhRaj/divisha-org
- Original verified source SHA: `5917cf8b2083f584e948f59d340721555b864d2e`
- Original branch: `feature/kernel-hardening-v22`
- Local documentation checkpoint: `6fe784a` (abbreviated SHA, owner terminal evidence)
- Active development branch: `feature/next-mvp-v1-2026-12-07`
- Owner reported a clean working tree after branch creation; both local branches pointed to `6fe784a`.
- Documentation checkpoint: three files, 605 insertions, one deletion; no application source changes reported.
- The new branch and documentation checkpoint have not been reported pushed. Remote verification of the new checkpoint is pending.
- The original source SHA remains the historical baseline; do not replace it with the documentation checkpoint.

## 3. Initial disclosure register

| ID | Classification | Disclosure and evidence | Status | Closure or next action |
|---|---|---|---|---|
| ED-001 | Runtime evidence | Owner reported PostgreSQL 16.11: 79 tests passed in 5.889 s; system checks passed | Owner-reported PASS | Preserve baseline; repeat applicable tests after changes |
| ED-002 | Runtime evidence | Owner reported SQLite 3.45.1: 79 tests passed in 3.010 s after migration synchronization | Owner-reported PASS | Repeat applicable dual-engine regression |
| ED-003 | Exception | M00-EX01: seven local SQLite migrations applied without pre-migration backup; subsequent checks and tests passed | Accepted local exception | Historical recovery snapshot unavailable; require verified backups for future destructive or hosted schema changes |
| ED-004 | Verification limitation | AI reviewer did not independently execute baseline runtime tests | Open | Obtain independent reproducible execution evidence where available |
| ED-005 | Security gap | PostgreSQL RLS, runtime role separation and tenant-safe database constraints not yet implemented/verified as target controls | Open; commercial release blocker | M01 and M06: direct database isolation tests under actual restricted runtime role |
| ED-006 | Infrastructure limitation | PostgreSQL primary locally; temporary hosted SQLite on PythonAnywhere Free under AD-02 | Accepted demo-only constraint; commercial release blocker | M06: approved PostgreSQL hosting and verified isolation before real private customer data |
| ED-007 | Verification gap | Frontend production build and explicit TypeScript baseline check not yet reported for this checkpoint | Open; M00 acceptance gate | M00-10: capture actual commands, exit status and results |
| ED-008 | Verification gap | Hosted runtime configuration and deployment checks not independently verified | Open | Verify hosted demo separately; target production checks in M06 |
| ED-009 | Review limitation | Complete migration and test-assertion review outstanding | Open | Review affected migrations and assertions during milestones; complete applicable release review |
| ED-010 | Release status | Production security approval not granted; local regression success is not certification | Open; commercial release blocker | M06 mandatory security, recovery, runtime and owner approval gates |
| ED-011 | Documentation exception | Owner explicitly accepted three Markdown trailing-space warnings used for hard line breaks | Accepted | No general waiver for source-code whitespace; preserve intended formatting |
| ED-012 | Proposed design | M03 initial website uses approved existing draft structure; M04 migrates to versioned CMS | Direction recorded; exact schema approval pending | M03 design review and M04 migration/rollback review |
| ED-013 | Documentation review limitation | Consolidated content reviewed; subsequent corrections checked using owner terminal excerpts and grep, not a complete final diff; extra Markdown bullet correction not confirmed | Accepted documentation milestone with limitation | Confirm final formatting and relevant content before relying on it; no architectural change inferred |
| ED-014 | Source evidence | Original GitHub baseline verified; local documentation commit and dated branch reported by owner | Local checkpoint verified from terminal output | Record full commit SHA and verify remote after separately approved push |
| ED-015 | Planning decision | Task IDs, priorities and component ownership in backlog are proposed planning choices | Recorded; individual task scope pending | Approve each implementation slice before changes |
| ED-016 | Security review | Dependency/secret scanning, privileged MFA, rate limiting, audit integrity and recovery rehearsal remain outstanding release gates | Open | M01/M06 evidence and resolution before commercial release |
| ED-017 | Compatibility limitation | SQLite does not provide PostgreSQL RLS or equivalent row-level locking | Accepted demo-only constraint | Never report SQLite tests as PostgreSQL isolation or concurrency evidence |
| ED-018 | Data governance | Existing tenants and content are dummy data per owner; controlled reset allowed in principle only | No reset authorized or performed in M00 | Separate execution approval, environment verification, backup and recovery plan |

## 4. Approved decisions and deferred work

AD-01 through AD-10 are recorded in `Next_MVP_Baseline_V1.md` and the V2.2 architecture addendum. Preserve Django 6.1.3, Next.js 16.4.6, modular monolith, security-first delivery, feature-driven architecture, business-independent profiles, minimal versioned CMS and Django management panels initially. The owner approved the dated development branch name. The technical lead proposed this dedicated register and its identifiers; individual implementation details remain subject to approval.

Sequence: M00 baseline → M01 Secure Foundation → M02 Universal Feature Engine → M03 Tenant Provisioning → M04 Versioned CMS → M05 Data-driven Frontend → M06 Production Release. Phase 2 product flexibility and Phase 3 operational modules remain deferred. Long-term organizational scopes, scoped feature availability and multiple websites are not rejected architecture requirements. Resolve any mandatory contract deviation through explicit approval.

## 5. Evidence and status rules

- Distinguish source inspection from runtime execution and owner-reported evidence from independently reproduced evidence.
- Record exact revision, environment, command, actual outcome, evidence source and date for new verification.
- Use Open, In progress, Verified, Closed or Accepted exception as appropriate. A proposed decision is not an approved implementation.
- Never close a security risk merely because an unrelated regression suite passes.
- Preserve historical entries; append dated closure evidence rather than erasing limitations. Accepted exceptions must state scope and approver.
- Update the register when material findings, decisions, exceptions or closure evidence arise; avoid duplicating routine task logs.

## 6. New disclosure template

| Field | Value |
|---|---|
| ID | ED-NNN |
| Date / milestone | |
| Classification | Fact / risk / exception / decision / verification gap |
| Description and impact | |
| Source revision and evidence | |
| Responsible role | |
| Status | |
| Required action and acceptance criteria | |
| Owner approval, if required | |
| Closure date and evidence | |

## 7. Related documents

- [Next-MVP Baseline](Next_MVP_Baseline_V1.md)
- [Master Implementation Backlog](Master_Implementation_Backlog.md)
- [Development Workflow](Development_Workflow_V2.md)
- [Milestone Acceptance Checklist](Milestone_Acceptance_Checklist.md)
- [Architecture Addendum](../architecture/Divisha_V2.2/06_Architecture_Addendum_and_Decisions.md)

## 8. Dated review evidence

- 7 December 2026 — ED-013: full supplied baseline, backlog and disclosure register reviewed. Extra baseline bullet no longer present. Missing M03-03 and broken M03 table identified; original task restored in proposed corrected replacement. Section numbering, formatting and next-action references reconciled. Local installation and final verification remain pending; historical limitation above is retained.

## 9. Next action

Verify the corrected local documentation files and obtain approval for the first new documentation commit on `feature/next-mvp-v1-2026-12-07`. Complete frontend verification and M00 acceptance before starting M01. No application source modification, database reset, remote push, merge or deployment is authorized by this register alone.



---

## 10. Dated reconciliation — 12 December 2026

### 10.1 Current engineering checkpoint

- Project: Divisha Business OS.
- Architecture authority: Divisha Master Architecture V2.2.
- Repository: RehhRaj/divisha-org.
- Active branch: `feature/next-mvp-v1-2026-12-07`.
- Current HEAD: `441064ff32ce6d9063f164e4bc6375bd4a16a0c4`.
- Active milestone: M01-01D.
- Completed review step: R6.6.5 Step 6D.3C.2.
- Current review step: R6.6.5 Step 6D.4.
- Current frontend implementation contains uncommitted changes.
- Permanent frontend tests: 255.
- Environment tests: 83/83 PASS.
- Published API contract tests: 172/172 PASS.
- TypeScript compilation: PASS.
- Evidence classification: owner-reported local execution.
- Production acceptance: not granted.

Sections 1–9 preserve the historical opening checkpoint.
Their historical status and next-action statements must
not be interpreted as the current development position.

This reconciliation supplements the historical entries.
It does not replace the architecture, backlog, deferred
work register or milestone acceptance record.

### 10.2 Historical disclosure reconciliation

| ID | Current disposition | Evidence or remaining action |
|---|---|---|
| ED-004 | Open | Latest complete runtime evidence remains owner-reported. Do not represent source review as independent runtime execution. |
| ED-005 | Open; mandatory | PostgreSQL RLS, restricted runtime roles and tenant-safe database relationships remain required. |
| ED-006 | Accepted demo-only constraint | Hosted SQLite does not satisfy commercial PostgreSQL isolation requirements. |
| ED-007 | Verified within local frontend scope | Subsequent TypeScript checks and Next.js production builds passed. Actual Django integration and hosted deployment verification are separate gates. |
| ED-008 | Open | Local hosted-mode HTTPS simulation is not actual Vercel or PythonAnywhere deployment verification. |
| ED-009 | Open | Targeted frontend assertions reviewed and expanded. Complete project-wide migration and assertion review remains outstanding. |
| ED-010 | Open; release blocker | Production security approval has not been granted. |
| ED-014 | Local checkpoint updated | Current branch and HEAD recorded in Section 10.1. Uncommitted frontend implementation is not represented by HEAD alone. |
| ED-016 | Open | Outstanding dependency, secret scanning, MFA, rate limiting, audit integrity and recovery controls remain applicable. |
| ED-017 | Accepted demo-only constraint | SQLite results must not be treated as PostgreSQL RLS or row-locking evidence. |
| ED-018 | Preserved | Existing sample data governance remains applicable. No database reset or deletion authorized. |

### 10.3 ED-R6.6.5-01 — Environment policy evaluation

Classification: Deferred architectural improvement.

Status: OPEN / DEFERRED by project owner.

The metadata implementation evaluates local environment
classification separately from the published URL policy.

Both evaluations use centralized environment classification.
No demonstrated security vulnerability or functional failure
has been established from the separate evaluation.

The proposed improvement is to carry validated environment
state through the successful PageLoadResult where appropriate.

The owner explicitly deferred implementation on
12 December 2026.

Subsequent local hosted-mode HTTPS simulation passed.
Actual hosted deployment and actual Django integration
remain separate pending verification activities.

Preserve the original standalone disclosure:

[ED-R6.6.5-01](ED-R6.6.5-01.md)

Review trigger: later owner-approved implementation scope.
Do not automatically implement during documentation closure.

### 10.4 ED-R6.6.5-02 — Reference implementations

Classification: Owner clarification and product scope.

Status: Recorded; ongoing development requirement.

The project owner clarified on 12 December 2026 that
existing tenants, fields, layouts, templates, variants
and designs were primarily created for testing and
reference implementation purposes.

They are not the final commercial product specification.

Future development is expected to introduce new fields,
structured content, layouts, templates, business-specific
functionality and management interfaces.

Current contract hardening establishes a secure and
consistent implementation baseline. It must not prevent
approved future schema or product evolution.

Required fields in the current published API contract
describe the current response structure. They do not
necessarily require every tenant to supply a non-empty
business value.

Future contract changes must follow approved validation,
compatibility, migration, authorization, publication,
testing and documentation procedures.

This clarification does not change Architecture V2.2,
the approved development sequence or mandatory security
requirements.

It does not authorize deletion or resetting of existing data.

### 10.5 ED-R6.6.5-03 — Next.js framework compatibility

Classification: Framework compatibility limitation.

Status: Conditionally accepted within tested local scope.

The current frontend uses a module-level WeakMap keyed
by the object returned from the Next.js headers() API.

The stored value is a pending PageLoadResult promise.
This prevents duplicate backend requests during the
tested metadata, rendering and error-recovery lifecycle.

Installed Next.js 16.4.6 implementation was inspected.
Owner-reported runtime tests support request deduplication
and cross-request isolation in the tested scenarios.

Stable headers object identity across all future framework
versions and rendering paths is not treated as a documented
universal framework guarantee.

The implementation must not become a persistent shared
tenant content cache.

No exhaustive memory-retention or garbage-collection
profiling has been performed.

Required action:

- Retain request-scoped isolation and generic errors.
- Preserve unique request IDs and six-second API timeout.
- Preserve redirect rejection and no-store behavior.
- Repeat runtime isolation and deduplication regression
  tests before accepting framework upgrades.
- Reassess the implementation if framework lifecycle
  behavior changes.

### 10.6 ED-R6.6.5-04 — Canonical hostname configuration

Classification: Architectural configuration limitation.

Status: OPEN.

The frontend retains a hardcoded platform canonical
hostname alias for www.divisha.org.

Local canonical suppression and hosted-mode canonical
behavior passed the applicable mock runtime tests.

Future environment-driven canonical alias configuration
requires approved design and integration verification.

Review during the applicable M05 configuration and
metadata work, or earlier if a concrete defect is found.

No implementation change authorized by this entry.

### 10.7 ED-R6.6.5-05 — Tenant login URL coupling

Classification: Architectural coupling.

Status: OPEN.

The frontend derives the tenant login URL from the
configured Django API origin.

This is consistent with the current Django management
panel implementation but couples the API transport
origin to the management interface location.

Future portal routing or management architecture may
require separate validated configuration.

Preserve existing login functionality until an approved
replacement is implemented and verified.

Actual Django login integration remains to be checked.

### 10.8 ED-R6.6.5-06 — Frontend contract hardening

Classification: Local implementation verification.

Status: Verified within tested local scope.

Completed work includes:

- Environment classification and API origin validation.
- Explicit local development domain policy.
- Strict HTTP and HTTPS URL authority validation.
- Published response runtime validation.
- TypeScript published tenant contract alignment.
- Image URL validation.
- WhatsApp URL validation.
- Navigation anchor validation.
- Metadata and error-response regression coverage.

Permanent frontend test baseline:

| Category | Tests passed |
|---|---:|
| Environment | 83 |
| Published API contract | 172 |
| Total | 255 |

No failed, cancelled, skipped or todo tests were reported.

The latest 29 permanent tests cover WhatsApp and
navigation validation under hosted and local URL policies.

The preceding complete three-profile runtime regression
passed with 226 permanent tests per profile.

The consolidated three-profile runtime regression
against the latest 255-test baseline remains pending.

Evidence:

- Latest test evidence:
  `/tmp/divisha-navigation-contract.GFCBLl`
- Previous complete three-profile regression:
  `/tmp/divisha-https-regression.3nt2Fr`
- Latest contract test SHA-256:
  `c32f9d8348d07081707824208d4b836311115406ad376f80e4d484595cf28fb2`

Evidence is owner-reported local execution.

URL syntax validation does not establish external resource
trustworthiness or actual WhatsApp number registration.

This entry does not establish complete project security
or production readiness.

### 10.9 ED-R6.6.5-07 — Actual Django integration

Classification: Outstanding integration verification.

Status: OPEN.

Mock API runtime tests do not establish compatibility
with the actual Django application and database.

Required verification at R6.7:

- Actual local Django API with PostgreSQL.
- Platform, business and tenant page responses.
- Published content and metadata.
- Navigation, favicon and login links.
- Tenant hostname resolution and isolation.
- Missing, inactive and unpublished tenant behavior.
- Applicable invalid request and error handling.
- Frontend build using the actual Django API origin.

Do not reuse a mock-origin build as actual integration
evidence.

Hosted deployment and dual-engine acceptance remain
separate verification activities.

### 10.10 ED-R6.6.5-08 — Field development handbook

Classification: Owner-requested documentation deliverable.

Status: OPEN / PENDING.

Proposed document:

`Divisha_Field_Development_and_Testing_Handbook.md`

Proposed location: `docs/engineering/`.

Purpose: enable the project owner and future developers
to understand, implement, test and maintain new fields
without weakening architecture or security contracts.

The handbook must explain:

1. Field requirements and ownership classification.
2. Field type, default, nullability and validation.
3. Database model and migration requirements.
4. Tenant authorization and resource boundaries.
5. Tenant management forms and admin integration.
6. Draft and published content lifecycle.
7. Service-layer validation and audit requirements.
8. Django Ninja schema and API response changes.
9. Frontend runtime contract changes.
10. TypeScript interface and component changes.
11. Positive, negative and boundary tests.
12. Cross-tenant and authorization tests.
13. Migration and existing-data compatibility tests.
14. Frontend runtime and integration regression tests.
15. Verification commands and acceptance criteria.
16. Documentation, rollback and release requirements.

Include worked examples, execution flow diagrams,
affected file locations, code changes and explanations.

The handbook must distinguish the current reference
implementation from the future versioned CMS architecture.

Prepare against the applicable verified implementation
at an appropriate owner-approved milestone.

Do not introduce new product fields during M01-01D
merely to complete this documentation deliverable.

### 10.11 ED-R6.6.5-09 — Durable evidence preservation

Classification: Evidence retention limitation.

Status: OPEN.

Several regression and diagnostic artifacts currently
exist under temporary operating-system directories.

Temporary evidence may disappear after restart or cleanup.

Required action at R6.6.6:

- Identify the applicable final evidence directories.
- Review logs for sensitive information.
- Preserve relevant evidence outside temporary directories.
- Record source checksums and execution context.
- Preserve test summaries and actual outcomes.
- Exclude credentials, private keys and unrelated data.
- Record missing historical evidence transparently.

Evidence retention does not authorize committing raw logs
or private operational artifacts to the repository.

### 10.12 Current next action

Complete engineering disclosure reconciliation and
consolidated frontend security acceptance.

Then complete:

1. Runtime documentation and final regression verification.
2. R6.6.6 durable evidence preservation.
3. R6.7 actual Django integration.
4. R6.8 M01-01D final acceptance.
5. Remaining approved M01-01 acceptance activities.

Architecture V2.2 and the approved milestone sequence
remain unchanged.

No commit, push, merge, deployment, database reset or
destructive operation is authorized by this reconciliation.
