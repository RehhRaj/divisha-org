# Divisha Business OS — Deferred Work Register V1.0

**Opened:** 7 December 2026

**Milestone:** M00-10D.1

**Authority:** Divisha V2.2 architecture contracts and approved Next-MVP decisions AD-01–AD-10.

**Status:** Initial register approved for preparation by project owner; entries open unless explicitly closed. M00 final acceptance pending.

## 1. Purpose and authority

Track postponed verification, scheduled mandatory engineering work and future product development without losing requirements between milestones, developers or AI sessions. This register does not replace the architecture, backlog or disclosure register and does not authorize implementation, expenditure, deployment or security exceptions.

The owner approved carrying outstanding M00 work into the applicable milestones and creating this register. Exact implementation designs and any further deferral require separate approval. The technical lead proposes the identifiers, detailed mappings and closure criteria below.

## 2. Source and evidence checkpoint

- Repository: `RehhRaj/divisha-org`.
- Original source baseline: `5917cf8b2083f584e948f59d340721555b864d2e`.
- Active branch: `feature/next-mvp-v1-2026-12-07`.
- Local engineering documentation checkpoint: `60d457258b6540ff774b43a875971c12b8da49e6`.
- Owner reported a clean working tree, TypeScript 5.9.3 with `tsc --noEmit` exit code 0, and Next.js 16.4.6 production build exit code 0 on 7 December 2026.
- Earlier owner-reported PostgreSQL and SQLite regression results: 79/79 on each engine; no pending migrations after synchronization.
- Runtime results have not been independently reproduced by the AI reviewer. Remote verification of the new branch remains pending.
- ED-007 frontend verification has supporting closure evidence; formal reconciliation belongs in the M00 closure record. Build success does not verify live API integration or hosted security.

## 3. Classification and governance

- **Deferred verification (DV):** outstanding evidence or review carried beyond M00.
- **Scheduled mandatory work (SM):** existing required implementation or release controls; not exemptions from architecture contracts.
- **Deferred product development (PD):** approved roadmap sequencing; no authorization to implement ahead of scope.
- Status: Open, In progress, Blocked, Verified, Closed, or Superseded with approval and traceable replacement. All initial DW entries are Open.
- Responsible role for all initial entries: technical lead (architecture, development and security), with owner executing local checks and approving scope, infrastructure and acceptance. Independent review must be identified as such; AI source inspection is not independent runtime execution.
- Review at every milestone start and acceptance, and before any affected release or destructive operation. Further deferral requires a reason, risk assessment, new trigger and owner approval.
- A mandatory release gate cannot be waived merely by moving its target date. Unresolved mandatory security controls block commercial private-data release.
- Preserve historical decisions and append dated closure evidence. Never include secrets or private customer data.

## 4. Initial engineering register

All entries identified during M00; initial disposition approved in the M00-10D discussion on 7 December 2026. Detailed task mappings below are technical-lead planning choices, subject to milestone design review.

| ID | Class | Outstanding work | Target / backlog reference | Disclosure | Release impact |
|---|---|---|---|---|---|
| DW-001 | DV | Independent runtime verification | M01–M06; M01-12, M06-01/03 | ED-004 | Mandatory controls need reproducible evidence; independent review where available |
| DW-002 | DV | Complete migration review | M01 onward; M01-08/12, M02-06, M04-01, M06-01 | ED-009 | Unsafe or unverified required migrations block release |
| DW-003 | DV | Complete test-assertion review | M01 onward; M01-12, M02-06, M03-06, M04-06, M05-06, M06-01 | ED-009 | Missing mandatory security coverage blocks release |
| DW-004 | SM | PostgreSQL RLS | M01-09–12; M06-04 | ED-005 | Mandatory blocker |
| DW-005 | SM | Tenant-safe database constraints | M01-08/11/12; extend in M02–M04 | ED-005 | Mandatory blocker |
| DW-006 | SM | Migration/runtime database role separation | M01-09/10/12; M06-04 | ED-005 | Mandatory blocker |
| DW-007 | DV | Hosted SQLite demonstration verification | M01-01; M06 demo verification separately | ED-008, ED-017 | Blocks acceptance of affected demo deployment; cannot satisfy commercial gates |
| DW-008 | SM | Dependency vulnerability and secret scanning | M01 security review; M06-02 | ED-016 | Unresolved release-blocking findings block release |
| DW-009 | SM | Privileged account MFA | M01-06 tracks; M06-03 verifies | ED-016 | Mandatory blocker |
| DW-010 | SM | Production PostgreSQL hosting | M06-04 | ED-006 | Mandatory blocker; owner infrastructure approval required |
| DW-011 | SM | Backup, restore and recovery rehearsal | M06-05; backups before affected operations | ED-003, ED-016 | Mandatory blocker; earlier backup obligations remain |
| DW-012 | DV | Independent production security assessment | M06-03/06/07 | ED-004, ED-010, ED-016 | Mandatory security evidence required; independent assessment availability must be disclosed |

## 5. Reasons, risks and closure criteria

### DW-001 — Independent runtime verification

Reason: M00 runtime checks were executed by the owner, not independently by the AI reviewer. Risk: environment-specific failures or evidence gaps may remain. Closure: record reproducible commands, exact revision, environment, actual outcomes and reviewer identity for applicable milestone checks; document any remaining independent-review limitation at release. Do not relabel owner evidence as independent.

### DW-002 — Complete migration review

Reason: baseline migration consistency checks do not establish correctness of every migration. Risk: unsafe schema transitions, ownership violations or data loss. Closure: review existing and affected migrations, engine-specific behavior, constraints, upgrade paths and recovery; test applicable migrations on both engines and document remaining scope before acceptance. Require verified backups before destructive or hosted schema changes.

### DW-003 — Complete test-assertion review

Reason: passing 79 tests per engine does not prove assertion completeness. Risk: false confidence and missing negative cases. Closure: map assertions to affected contracts and acceptance criteria, review fixtures and failure paths, add missing regression coverage and record actual execution. Complete applicable release coverage review by M06.

### DW-004 — PostgreSQL RLS

Reason: security implementation belongs to M01, not baseline verification. Risk: database-level tenant isolation is not established. Closure: implement reviewed policies and FORCE RLS where applicable, transaction-local context and narrow public bootstrap; test direct SQL reads/writes, missing/wrong context and connection reuse under restricted runtime role. Verify target hosting in M06.

### DW-005 — Tenant-safe database constraints

Reason: ownership inventory and schema design require M01 review. Risk: cross-tenant relationships and orphaned ownership. Closure: classify global/tenant tables, enforce required non-null ownership and tenant-safe relationships, reject invalid cross-tenant references, review migrations and extend controls to new tables in later milestones.

### DW-006 — Database role separation

Reason: PostgreSQL role and context design scheduled in M01. Risk: owner, superuser or BYPASSRLS runtime privileges can defeat isolation. Closure: verify separate migration and least-privilege runtime roles; runtime non-owner, non-superuser, no BYPASSRLS; prove policy enforcement and verify actual target deployment credentials without exposing secrets.

### DW-007 — Hosted SQLite demonstration verification

Reason: hosted runtime was not independently verified during M00. Risk: configuration drift, routing failures and unsafe demo assumptions. Closure: verify applicable hosted settings, schema state, public routes and authorized panel boundaries using demo-safe checks; record actual evidence. SQLite remains demo-only, without PostgreSQL RLS or equivalent row-level locking. Do not run development tests against production databases.

### DW-008 — Dependency and secret scanning

Reason: installed-version and dependency-consistency checks are not security scans. Risk: vulnerable packages or exposed credentials. Closure: scan applicable dependencies and repository secrets, review findings, remediate release-blocking risks, record tool/version/date/results and approved disposition. Never record actual secrets in this register.

### DW-009 — Privileged account MFA

Reason: mechanism and integration require security design review. Risk: privileged account compromise. Closure: approve and implement privileged MFA, test enforcement and recovery paths, verify session/revocation controls and target runtime before commercial release.

### DW-010 — Production PostgreSQL hosting

Reason: current PythonAnywhere Free SQLite hosting is a temporary demo constraint under AD-02. Risk: commercial isolation requirements cannot be met by that SQLite environment. Closure: owner approves hosting, PostgreSQL target provisioned, runtime/migration roles, RLS, TLS, secrets, routing and recovery verified. No real private customer data or full production security approval before these controls pass.

### DW-011 — Backup, restore and recovery rehearsal

Reason: full release recovery rehearsal scheduled for M06. Risk: unrecoverable data loss or failed deployment rollback. Closure: create verified recoverable backup, restore in isolated environment, rehearse rollback and document evidence. M00-EX01 remains a historical local dummy-data exception; the missing pre-migration snapshot cannot be recreated retroactively. Future destructive operations and hosted schema changes require verified backups beforehand, regardless of milestone.

### DW-012 — Independent production security assessment

Reason: target controls and hosting are not yet implemented. Risk: undiscovered authorization, isolation or operational vulnerabilities. Closure: review threat boundaries and actual target runtime, verify mandatory security controls and negative tests, resolve release-blocking findings, record assessor/evidence and limitations. Obtain independent assessment where available; if unavailable, explicitly review the limitation with the owner without waiving mandatory controls. Separate merge, deployment and final production approvals remain required.

## 6. Deferred product development

These grouped tracking entries reference the existing Master Implementation Backlog rather than duplicating its acceptance criteria. All are Open; implement only after prerequisites and scope approval.

| ID | Class | Scope | Trigger / backlog |
|---|---|---|---|
| DW-013 | PD | Template catalog, business profiles, onboarding, reusable layouts and structured management UI | Phase 2 after Phase 1; P2-01–04 |
| DW-014 | PD | External domains, media, multipage/additional websites, caching, SEO and localization | Phase 2 after Phase 1; P2-05–09 |
| DW-015 | PD | Advanced organizational scopes and scoped availability | P3-01; review minimum mandatory boundaries before affected M01–M04 design |
| DW-016 | PD | Restaurant, school, facility, logistics and professional-service modules | P3-02–05; approved domain requirements |
| DW-017 | PD | Accounting, billing, entitlement automation, advanced permissions, workflow and custom fields | P3-06–07; approved domain requirements |
| DW-018 | PD | Outbox, integrations, reporting, quotas, AI, offline/mobile and service extraction | P3-08–10; measured need and approved design |

Reason for DW-013–018: prioritize secure Next-MVP delivery and avoid speculative expansion. Risk: future features may be forgotten or early designs may impose permanent constraints. Closure: retain backlog references and architecture provisions; approve scope and verify relevant backlog acceptance criteria before closing each group. Security-critical requirements, minimum organizational ownership and scoped availability, and multi-site-safe design must be addressed when required by V2.2 contracts; advanced product deferral is not a waiver. Resolve mandatory contract deviations explicitly before affected implementation.

## 7. Milestone review and release rules

At milestone start, identify due DW entries and their dependencies. At acceptance, record completed evidence, open risks, blockers and any approved rescheduling. M01 cannot be accepted by silently moving its mandatory security tasks to M06. M06 must verify actual PostgreSQL target controls, required security evidence, recovery and release gates. Hosted SQLite demonstration acceptance is separate from commercial production acceptance.

No commit, push, merge, deployment, database reset or hosting purchase is authorized by this register alone.

## 8. New entry and closure template

| Field | Value |
|---|---|
| ID | DW-NNN |
| Identified date / milestone | |
| Classification | DV / SM / PD |
| Requirement and source contract | |
| Backlog / disclosure references | |
| Reason for deferral or scheduling | |
| Risk and interim safeguards | |
| Target milestone / trigger | |
| Responsible role | |
| Release blocker / acceptance impact | |
| Status | Open |
| Closure criteria | |
| Owner approval / date | |
| Rescheduling history | |
| Closure evidence, revision, date and reviewer | |

## 9. Related documents

- [Next-MVP Baseline](Next_MVP_Baseline_V1.md)
- [Master Implementation Backlog](Master_Implementation_Backlog.md)
- [Engineering Disclosure Register](Engineering_Disclosure_Register.md)
- [Development Workflow](Development_Workflow_V2.md)
- [Milestone Acceptance Checklist](Milestone_Acceptance_Checklist.md)
- [Architecture Addendum](../architecture/Divisha_V2.2/06_Architecture_Addendum_and_Decisions.md)

## 10. Next action

Install and verify this register, reconcile frontend evidence and deferred-work references in the M00 closure record, obtain final M00 acceptance, then commit and push only with owner approval. Start M01 in a new milestone chat using the verified repository checkpoint and these documents. No additional documentation framework is required for M00.


---

## 11. Dated reconciliation — 12 December 2026

### 11.1 Current checkpoint

- Architecture: Divisha Master Architecture V2.2.
- Branch: `feature/next-mvp-v1-2026-12-07`.
- HEAD: `441064ff32ce6d9063f164e4bc6375bd4a16a0c4`.
- Active milestone: M01-01D.
- Review step: R6.6.5 Step 6D.4.3.
- Permanent frontend tests: 255/255 PASS.
- TypeScript compilation: PASS.
- Evidence classification: owner-reported local execution.
- Current frontend changes remain uncommitted.
- Production acceptance has not been granted.

Sections 1–10 preserve the historical M00 checkpoint.
Their historical next-action statements do not represent
the current development position.

### 11.2 Existing deferred work

All existing DW-001 through DW-018 entries are preserved.

No mandatory security or commercial release requirement
is waived, removed or rescheduled by this reconciliation.

Targeted frontend testing provides partial evidence
towards DW-003 but does not close the complete
project-wide test-assertion review.

Local hosted-mode HTTPS simulation does not close
DW-007 or establish actual hosted deployment acceptance.

Owner-reported runtime evidence does not close DW-001.

PostgreSQL isolation, restricted runtime roles,
tenant-safe database constraints, privileged MFA,
dependency and secret scanning, recovery rehearsal
and production security assessment remain applicable.

### 11.3 Additional tracking entries

| ID | Classification | Outstanding work | Target / trigger | Disclosure |
|---|---|---|---|---|
| DW-019 | Architectural improvement | Unified request-level environment policy evaluation | Later owner-approved scope | ED-R6.6.5-01 |
| DW-020 | Scheduled mandatory verification | Framework lifecycle compatibility regression | Before framework upgrade acceptance | ED-R6.6.5-03 |
| DW-021 | Architectural improvement | Environment-driven canonical hostname aliases | Applicable M05 configuration work | ED-R6.6.5-04 |
| DW-022 | Architectural improvement | Tenant management URL configuration | Approved portal or management design | ED-R6.6.5-05 |
| DW-023 | Outstanding integration verification | Actual Django API integration | R6.7; before M01-01D acceptance | ED-R6.6.5-07 |
| DW-024 | Documentation deliverable | Field Development and Testing Handbook | Proposed after M01-01D acceptance; owner-approved scope | ED-R6.6.5-08 |
| DW-025 | Outstanding evidence preservation | Durable regression and diagnostic evidence | R6.6.6 | ED-R6.6.5-09 |

All additional entries remain OPEN unless separately
verified and closed.

These entries supplement the original DV, SM and PD
tracking categories with explicit architectural and
documentation work descriptions.

The technical lead proposes the identifiers, detailed
scope and closure criteria. They do not independently
authorize implementation or further deferral.

### 11.4 DW-019 — Environment policy evaluation

Status: OPEN / DEFERRED by project owner.

Reason:
The metadata implementation evaluates local environment
classification separately from the published URL policy.

Current safeguard:
Both evaluations use centralized environment classification.

Risk:
Future policy changes could introduce inconsistent
behavior if the two consumers are not maintained together.

No demonstrated vulnerability or functional failure
has been established from the current implementation.

Proposed improvement:
Carry validated environment state through the successful
PageLoadResult where appropriate.

Closure criteria:

- Review and approve the implementation scope.
- Preserve request-scoped isolation.
- Avoid duplicated environment policy logic.
- Preserve local canonical suppression.
- Preserve hosted canonical behavior.
- Pass applicable local and hosted-mode regression tests.

Owner explicitly deferred implementation on
12 December 2026.

Do not implement automatically during M01-01D closure.

### 11.5 DW-020 — Framework compatibility regression

Status: OPEN; recurring verification requirement.

Reason:
The request-scoped WeakMap depends on the observed
Next.js headers object lifecycle.

Current safeguard:
Next.js 16.4.6 source inspection and owner-reported
runtime regression support the current implementation
within the tested scope.

Risk:
Future framework versions or rendering paths may
change request object identity or lifecycle behavior.

Closure criteria for each applicable upgrade:

- Review framework lifecycle changes.
- Verify metadata and page request deduplication.
- Verify error-recovery request behavior.
- Verify concurrent tenant isolation.
- Verify concurrent requests for the same tenant.
- Verify unique request identifiers.
- Verify timeout and redirect rejection behavior.
- Review request-cache lifetime and retention concerns.
- Record the tested framework version and evidence.

Do not accept an affected framework upgrade solely
because compilation and production build succeed.

### 11.6 DW-021 — Canonical hostname configuration

Status: OPEN.

Reason:
The current frontend retains a hardcoded platform
canonical hostname alias.

Target:
Applicable M05 configuration and metadata work,
or earlier approved correction if a concrete defect
is established.

Closure criteria:

- Approve environment-driven canonical alias design.
- Validate configured domains and aliases.
- Preserve tenant-specific canonical behavior.
- Preserve local canonical suppression.
- Reject malformed hostname configurations.
- Verify actual backend and frontend integration.
- Pass metadata and runtime regression tests.

### 11.7 DW-022 — Tenant management URL configuration

Status: OPEN.

Reason:
The current tenant login URL is derived from the
configured Django API origin.

Target:
Applicable approved portal or management architecture.

Closure criteria:

- Approve management URL configuration requirements.
- Validate the configured management origin.
- Preserve secure transport requirements.
- Preserve tenant login and authorization boundaries.
- Verify actual login routing.
- Verify local and hosted configuration behavior.
- Pass applicable security and integration tests.

Do not introduce a separate portal architecture
without approved requirements.

### 11.8 DW-023 — Actual Django integration

Status: OPEN.

Acceptance impact:
Mandatory for M01-01D integration acceptance.

Reason:
Mock API regression does not establish compatibility
with the actual Django application and database.

Target: R6.7.

Closure criteria:

- Start the actual local Django application.
- Verify the intended PostgreSQL environment.
- Verify platform, business and tenant API responses.
- Verify published frontend content and metadata.
- Verify navigation, favicon and tenant login links.
- Verify hostname resolution and tenant boundaries.
- Verify missing, inactive and unpublished tenant behavior.
- Verify applicable negative request cases.
- Build the frontend using the actual Django API origin.
- Record commands, results and source revision.

Do not treat mock-origin builds as actual Django
integration evidence.

Do not modify production data.

Dual-engine and actual hosted deployment verification
remain separate acceptance activities.

### 11.9 DW-024 — Field development handbook

Status: OPEN / PENDING.

Owner-requested deliverable:

`docs/engineering/Divisha_Field_Development_and_Testing_Handbook.md`

Reason:
The owner requires comprehensive technical guidance
to independently introduce, modify, test and maintain
future application fields.

Existing tenants, fields, templates and layouts are
reference implementations rather than final commercial
product specifications.

Proposed delivery trigger:
After M01-01D acceptance, subject to owner-approved
documentation scope.

Closure criteria:

- Explain the complete field development lifecycle.
- Include actual file locations and code examples.
- Explain database models, migrations and validation.
- Explain tenant authorization and resource boundaries.
- Explain management forms and draft-to-publish services.
- Explain API schemas and frontend runtime contracts.
- Explain TypeScript and rendering changes.
- Include execution flow diagrams.
- Include positive, negative and security tests.
- Include migration and compatibility tests.
- Include commands, troubleshooting and acceptance checks.
- Distinguish public content from private business data.
- Distinguish current implementation from future CMS design.
- Explain rollback and release requirements.

The handbook must be reviewed against the applicable
verified source implementation.

Revisit relevant chapters when M04 and M05 introduce
the versioned CMS and data-driven frontend.

This documentation requirement does not authorize
premature product feature implementation.

### 11.10 DW-025 — Durable evidence preservation

Status: OPEN.

Target: R6.6.6.

Reason:
Temporary operating-system directories may be removed
during restart or cleanup.

Risk:
Loss of reproducible acceptance evidence and historical
diagnostic results.

Closure criteria:

- Identify applicable final evidence directories.
- Review evidence for sensitive information.
- Preserve relevant artifacts outside temporary storage.
- Record source checksums and execution context.
- Preserve actual test counts and runtime outcomes.
- Exclude credentials and private keys.
- Record unavailable historical evidence.
- Verify preserved evidence integrity.

Do not commit raw operational logs automatically.

### 11.11 Current next action

Complete consolidated frontend security acceptance,
runtime documentation and final regression verification.

Then complete R6.6.6 evidence preservation, R6.7 actual
Django integration and R6.8 M01-01D final acceptance.

Architecture V2.2 and the approved development sequence
remain unchanged.

Existing deferred product work remains subject to
approved milestone prerequisites.

No commit, push, merge, deployment, database reset,
hosting purchase or destructive operation is authorized
by this reconciliation.
