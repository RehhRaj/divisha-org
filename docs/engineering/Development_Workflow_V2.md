# Divisha Development Workflow V2

**Architecture baseline:** Divisha V2.2
**Development methodology:** One Logical Milestone at a Time
**Effective date:** 6 December 2026

## 1. Purpose

Establish a repeatable engineering process for developing Divisha Business OS while maintaining architecture consistency, security, reliability and project-owner learning.

## 2. Development principles

- Incremental architectural refactoring.
- One logical milestone at a time.
- Coordinated multi-file implementation.
- Security by design.
- Automated regression verification.
- Explicit release approval.
- Continuous technical documentation.

The previous one-file-at-a-time approach remains available for isolated fixes, sensitive configuration changes and complex debugging.

## 3. Milestone lifecycle

### Stage 1 — Discovery

Inspect the current repository, branch, Git status, architecture contracts and relevant source files.

Identify existing functionality, dependencies, risks and unresolved issues.

### Stage 2 — Design

Define:

- Milestone identifier and objective.
- In-scope and out-of-scope requirements.
- Expected affected files.
- Architecture and security requirements.
- Database and API implications.
- Acceptance criteria.
- Test strategy.
- Rollback strategy.

### Stage 3 — Approval

Obtain project-owner approval for the logical milestone before implementation.

Approval covers the related files and changes necessary to deliver the agreed outcome.

Material scope expansion requires additional approval.

### Stage 4 — Implementation

Implement the approved milestone on the designated development branch.

Related models, services, policies, views, APIs, frontend components and tests may be modified together.

Preserve unrelated modifications and existing working functionality.

### Stage 5 — Verification

Execute applicable system checks, migration checks, targeted tests, full regression tests and frontend checks.

Verify both supported database environments where relevant.

Investigate failures rather than bypassing tests.

### Stage 6 — Review

Review the consolidated source diff against:

- Architecture contracts.
- Security requirements.
- Acceptance criteria.
- Backward compatibility.
- Maintainability.
- Data integrity.
- Operational safety.

Report unresolved findings explicitly.

### Stage 7 — Documentation

Prepare a technical implementation report explaining the changes, execution flow, design decisions, testing evidence, limitations and rollback procedure.

Update relevant repository documentation.

### Stage 8 — Version control

After verification and approval, create a logical Git commit or a small coherent series of commits.

Push to the approved development branch.

Verify the remote checkpoint.

### Stage 9 — Release

Main branch integration and production deployment require separate approval.

Perform environment-specific verification and smoke testing before declaring production readiness.

## 4. Responsibilities

### Project Owner

Approves business requirements, milestone scope, architectural decisions, commits and releases.

### Architecture and Security Reviewer

Defines architecture requirements, security policies, acceptance criteria and review findings.

### Implementation Agent

Inspects source code, implements approved changes, executes available tests, resolves defects and produces implementation evidence.

These responsibilities may be performed by different tools or people. All results require appropriate verification.

## 5. Milestone status definitions

| Status | Meaning |
|---|---|
| Proposed | Scope identified |
| Approved | Implementation authorized |
| In progress | Implementation underway |
| Blocked | Required dependency or decision unavailable |
| Implemented | Code written but not fully verified |
| Verified | Required checks completed |
| Accepted | Project owner accepts the result |
| Committed | Verified changes recorded in Git |
| Deployed | Changes released to the target environment |
| Production verified | Target runtime checks completed |

Do not confuse local verification with production readiness.

## 6. Evidence policy

Record the branch, commit, affected files, commands, test results and unresolved risks.

Distinguish independently executed checks from project-owner-reported results.

Never fabricate execution evidence.

## 7. Change control

Do not combine unrelated business features, architecture refactoring or security changes into a single milestone.

New dependencies, breaking API changes, destructive migrations and production changes require explicit review and approval.

## 8. Learning and maintainability

Every completed milestone should explain what changed, why it changed, how it works and how it can be modified safely in the future.

Development speed must not come at the cost of project understanding or maintainability.
## 9. Documentation-driven development

Documentation and implementation must evolve together.

When a requirement, architecture gap or technical limitation is discovered:

1. Inspect the existing implementation and relevant documentation.
2. Identify the gap between current behavior and the target architecture.
3. Determine whether the gap requires a documentation correction, implementation change or architectural decision.
4. Record actionable implementation work in the appropriate backlog.
5. Define priority, dependencies and acceptance criteria.
6. Implement the change within an approved logical milestone.
7. Verify the implementation.
8. Reconcile documentation with actual results.

Existing documentation may be updated, reorganized or replaced when necessary. Preserve important historical records and avoid conflicting sources of truth.

Material changes to approved architecture contracts require project-owner approval.

## 10. Future readiness without overengineering

The architecture must support incremental expansion without requiring every future capability to be implemented immediately.

Classify requirements as:

- Required now: Necessary for the current approved milestone.
- Foundation provision: A boundary or contract needed to avoid foreseeable architectural conflicts.
- Planned: Approved future implementation work.
- Deferred: Potentially useful but not currently required.
- Rejected: Evaluated and intentionally excluded.

Do not introduce implementation complexity solely because a future requirement is conceivable.

Every new abstraction, dependency, database model or infrastructure component must have a clear engineering justification.

Security, tenant isolation, data integrity and compatibility requirements must not be deferred merely to accelerate feature delivery.

## 11. Architecture decision records

Record significant architectural decisions when they affect system boundaries, security, data ownership, compatibility or long-term maintainability.

Each decision record should contain:

- Decision identifier and title.
- Context and problem.
- Alternatives considered.
- Selected approach and rationale.
- Consequences and risks.
- Implementation status.
- Approval status.
- Related milestones and architecture contracts.

A decision record describes a decision, not proof of implementation.

## 12. Documentation status

Documentation must distinguish between:

- Current verified implementation.
- Approved target architecture.
- Proposed design.
- Planned implementation.
- Deferred functionality.
- Historical or superseded information.

Do not present future architecture as currently implemented functionality.