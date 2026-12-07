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
