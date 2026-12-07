# Divisha V2.2 — Architecture Addendum and Decisions
**1 December 2026 | Agreed initial design baseline | Implementation verification pending**

## Decision register
| ADR | Decision | Rationale / consequence | Delivery |
|---|---|---|---|
| 022-01 | Separate tenant, legal entity and business unit | Multiple companies and activities; enforce resource scope | Stage 4 minimum model |
| 022-02 | Separate scoped availability from activation | Different units need different features; dependencies must respect scope | Stage 3 contract, Stage 4 slice |
| 022-03 | Multiple websites per tenant | Separate brands and domains; preserve existing URLs | Stage 5 |
| 022-04 | Domain-owned state machines and effective dates | Preserve historical calculations and integrity | First transactional slice |
| 022-05 | Reusable numbering with legal series rules | Concurrency and traceability | First issued document |
| 022-06 | Separate identity and domain profiles | Revocation and least privilege | Continuous, privileged MFA before commercial release |
| 022-07 | Adapter-based integrations and release flags | Provider independence and safe rollout | First integration/rollout |
| 022-08 | Authorized reporting and tenant quotas | Prevent disclosure and noisy neighbours | Incremental |
| 022-09 | Accessible localized UI and classified data | Usability and privacy | Continuous |
| 022-10 | Defer offline, AI and service extraction | Avoid speculative complexity | Measured need only |
| 022-11 | Freeze initial design baseline | Stop theoretical expansion; focus on verified implementation | Now |

Alternatives rejected for initial delivery: separate tenant for every activity, unrestricted tenant-wide access, permanent one-site constraint, mutable posted records, provider-specific core logic, speculative offline/AI engines and premature microservices. These choices preserve V2.1 kernel, RLS, modular monolith and feature-driven principles. Concrete schema and provider choices remain implementation decisions subject to contracts.

## Governance and precedence
Document 01 describes the system; 02 defines mandatory rules; 03 specifies target contracts; 04 guides AI developers; 05 defines release evidence; 06 records decisions. V2.2 supersedes conflicting earlier versions. If current documents conflict, stop the affected implementation and resolve via ADR; never weaken isolation or integrity silently. Preserve V2.0/V2.1 in Git history. New ADR requires problem, evidence, alternatives, owner, consequences, migration, security and acceptance tests. No new architecture version merely for speculative ideas.

## Readiness review
Design direction agreed by founder. Six documents consolidated from V2.1 and approved V2.2 discussion. Independent review, exact source audit, runtime tests, PostgreSQL RLS verification and production readiness remain pending. No numerical score or certification claimed. Next action: obtain current sanitized source and commit, verify baseline, perform gap analysis, then implement kernel hardening. No deployment or application modification in this documentation release.


---

## Next-MVP Architecture Decision Addendum

**Decision approval date:** 6 December 2026

**Documentation date:** 7 December 2026

**Status:** Approved delivery decisions; implementation and production verification pending.

### 1. Purpose

This addendum records the approved Next-MVP delivery decisions
while preserving the Divisha V2.2 architecture and its existing
decision register.

The original decisions 022-01 through 022-11 remain part of
the architecture history.

The Next-MVP decisions define implementation priorities,
temporary compatibility constraints and delivery boundaries.
They do not establish that the target architecture has already
been implemented.

### 2. Approved source baseline

- Repository: RehhRaj/divisha-org
- Branch: feature/kernel-hardening-v22
- Starting commit: 5917cf8b2083f584e948f59d340721555b864d2e
- Architecture authority: Divisha V2.2
- Existing application data: demonstration and testing data

### 3. Next-MVP decision register

| ID | Approved decision | Delivery |
|---|---|---|
| AD-01 | Preserve Django 6.1.3 and Next.js 16.4.6 | Continuous |
| AD-02 | PostgreSQL primary; temporary SQLite compatibility | M01-M06 |
| AD-03 | Permit controlled dummy-data reset with separate execution approval | When required |
| AD-04 | Retain modular monolith architecture | Continuous |
| AD-05 | Implement Security Kernel and PostgreSQL RLS first | M01 |
| AD-06 | Implement lightweight Universal Feature Engine V1 | M02 |
| AD-07 | Adopt business-independent architecture | M02-M05 |
| AD-08 | Implement minimal versioned CMS | M04 |
| AD-09 | Retain Django management panels initially | M01-M05 |
| AD-10 | Follow phased implementation roadmap | M00-M06 |

### 4. Database compatibility and security

PostgreSQL remains the primary development database and the
required target database for full production security approval.

SQLite is temporarily supported because the current hosted
demonstration environment uses PythonAnywhere Free.

Maintain one application codebase with appropriate
database-engine-aware implementation and migration behavior.

Mandatory requirements:

- Enforce application-level tenant authorization on both engines.
- Verify supported functionality using PostgreSQL and SQLite.
- Implement and test PostgreSQL Row-Level Security.
- Verify PostgreSQL runtime database roles and tenant constraints.
- Do not represent SQLite as equivalent to PostgreSQL RLS.
- Do not rely on SQLite for PostgreSQL row-level locking behavior.
- Do not approve real private customer data on the temporary
  SQLite demonstration deployment.
- Require PostgreSQL and verified isolation before full
  production security approval.

A hosting upgrade is not required immediately for local
development and demonstration testing.

### 5. Controlled demonstration-data reset

Existing tenants, users, business types and website content
are demonstration fixtures.

A controlled reset may be proposed where preserving obsolete
dummy-data structures would introduce unnecessary complexity.

This decision is not authorization to execute a reset.

Every destructive operation requires:

- Explicit project-owner approval.
- Verification of the target environment.
- Backup and recovery preparation.
- A documented execution plan.
- Post-operation integrity and regression verification.

Production data must not be reset under this decision.

### 6. Modular monolith and feature-driven architecture

Retain one Django backend deployment and a shared relational
database with explicit module ownership and service boundaries.

The Security Kernel provides shared authorization.

The Universal Feature Engine manages feature registration,
activation, dependencies and entitlement checks.

Business profiles recommend features and presentation defaults.
They must not grant authorization or permanently restrict
compatible features and renderers.

Website is the first real feature used to validate the
Universal Feature Engine V1.

Do not introduce microservices, speculative business modules,
billing automation or a feature marketplace during this slice.

### 7. Versioned CMS and management interface

The Next-MVP CMS must support validated drafts, immutable
published revisions, publication pointers, conflict handling
and controlled rollback.

Public websites must expose only authorized published content.

Retain Django-based management panels during the initial
implementation.

A full Next.js management dashboard and drag-and-drop page
builder are not required for the Next-MVP.

### 8. Relationship to existing V2.2 decisions

The following delivery boundaries preserve the long-term
architecture without prematurely implementing every capability.

| Existing decision | Next-MVP treatment |
|---|---|
| 022-01 | Preserve organizational boundaries; defer advanced organizational hierarchy |
| 022-02 | Preserve availability and activation separation; implement minimum required feature scope |
| 022-03 | Preserve the multiple-website target; review ownership and domain relationships in M03-M04 |
| 022-04 | Implement domain-specific state transitions when required |
| 022-05 | Defer numbering infrastructure until the first issued-document feature |
| 022-06 | Preserve identity separation and revocation; privileged MFA required before commercial release |
| 022-07 | Introduce integration adapters when required |
| 022-08 | Preserve reporting authorization; implement advanced reporting and quotas incrementally |
| 022-09 | Preserve accessibility, privacy and localization boundaries |
| 022-10 | Continue deferring speculative offline, AI and service extraction |
| 022-11 | Preserve the architecture baseline and focus on verified implementation |

A deferred implementation requirement is not a rejected
architecture requirement.

If a milestone requires deviation from a mandatory architecture
contract, stop the affected implementation and obtain explicit
approval for the deviation.

### 9. Approved implementation sequence

```mermaid
flowchart TD
    M00["M00 - Baseline verification"]
    M01["M01 - Secure Foundation"]
    M02["M02 - Universal Feature Engine"]
    M03["M03 - Tenant Provisioning"]
    M04["M04 - Versioned CMS"]
    M05["M05 - Data-driven Frontend"]
    M06["M06 - Production Release"]
    P2["Phase 2 - Product flexibility"]
    P3["Phase 3 - Advanced business modules"]

    M00 --> M01
    M01 --> M02
    M02 --> M03
    M03 --> M04
    M04 --> M05
    M05 --> M06
    M06 --> P2
    P2 --> P3
```

Each milestone requires approved scope, implementation,
verification, source review, documentation and acceptance.

### 10. Baseline verification evidence

The following local results were reported by the project owner:

- PostgreSQL 16.11: 79 tests passed.
- SQLite 3.45.1: 79 tests passed.
- Django system checks passed on both database engines.
- No model changes requiring new migrations.
- All existing local migrations applied.
- Zero pending local migrations.
- PostgreSQL restored as the primary development database.
- Local source HEAD matched the verified GitHub baseline.

These results establish local regression evidence.
They do not establish production readiness.

#### M00-EX01: Missing pre-migration SQLite backup

Seven existing migrations were applied to the local SQLite
demonstration database without taking a pre-migration backup.

Subsequent migration checks and all 79 tests passed.

The exception was accepted for the local demonstration
environment only.

A pre-migration recovery snapshot is unavailable.

This exception must not be treated as authorization to omit
required backups during future destructive operations or
hosted database changes.

### 11. Outstanding implementation and verification

- M00 documentation consistency review and final acceptance.
- Frontend production build verification.
- Security Kernel hardening.
- PostgreSQL tenant constraints and RLS implementation.
- Runtime database role verification.
- Universal Feature Engine implementation.
- Tenant provisioning and lifecycle management.
- Versioned CMS implementation.
- Data-driven frontend alignment.
- Independent security verification.
- Hosted environment verification.
- Backup and recovery verification.
- Production release approval.

### 12. Related engineering documents

- [Next-MVP Baseline V1](../../engineering/Next_MVP_Baseline_V1.md)
- [Master Implementation Backlog](../../engineering/Master_Implementation_Backlog.md)
- [Development Workflow V2](../../engineering/Development_Workflow_V2.md)
- [Milestone Acceptance Checklist](../../engineering/Milestone_Acceptance_Checklist.md)
- [Architecture Contracts](03_Architecture_Contracts.md)

The Next-MVP Baseline records approved delivery decisions
and verification evidence.

The Master Implementation Backlog defines actionable tasks,
priorities, dependencies and acceptance criteria.

The V2.2 architecture contracts remain authoritative except
where an explicit approved amendment applies.

### 13. Change control and approval

The project owner retains final authority over material
architecture changes, implementation scope, destructive
operations, commits, pushes, merges and releases.

The technical lead is responsible for architecture review,
security review, implementation planning and evidence-based
recommendations.

The approved decisions must be reconciled with actual
implementation and verification evidence throughout delivery.

No production readiness, security certification or
implementation completion is claimed by this addendum.
