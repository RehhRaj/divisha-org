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
