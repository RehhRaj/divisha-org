# Divisha Business OS — Agent Instructions

## 1. Project mission

Build a secure, extensible, feature-driven, multi-tenant Business Operating System.

The existing application originated as an MVP. Improve it through incremental architectural refactoring rather than an uncontrolled rewrite.

Preserve working functionality unless an approved milestone explicitly requires a change.

## 2. Architecture authority

The approved architecture baseline is Divisha V2.2.

Read the architecture documentation under:

`docs/architecture/Divisha_V2.2/`

Pay particular attention to:

`docs/architecture/Divisha_V2.2/03_Architecture_Contracts.md`

Do not silently override architecture contracts. Report conflicts and obtain approval before introducing architectural deviations.

## 3. Development methodology

Follow **One Logical Milestone at a Time**.

A milestone may modify multiple related files when necessary to deliver one coherent, independently verifiable outcome.

Before implementation:

- Inspect the current repository and Git status.
- Identify the approved milestone.
- Review relevant architecture contracts.
- Identify affected files and dependencies.
- Define implementation scope and acceptance criteria.
- Identify security, database and compatibility risks.

Do not introduce unrelated changes.

## 4. Technology baseline

Preserve the existing technology foundation:

- Django backend.
- Django Ninja API.
- Next.js frontend.
- PostgreSQL as the primary database.
- SQLite compatibility for currently supported environments.
- Modular monolith architecture.

Do not introduce new frameworks, infrastructure or dependencies without justification and approval.

## 5. Security requirements

- Deny access by default.
- Authentication does not imply authorization.
- Use trusted, immutable request contexts.
- Enforce tenant isolation.
- Separate platform and tenant authorization.
- Reject unknown capabilities.
- Enforce resource-specific and operation-specific permissions.
- Prevent unauthorized privilege escalation.
- Do not introduce implicit identity delegation or impersonation.
- Validate data before persistence.
- Route protected business writes through authorized services.
- Use transactions and audit records where required.
- Never expose credentials, secrets or sensitive data.
- Never weaken existing security controls merely to pass tests.

## 6. Database requirements

- Preserve existing data.
- Use tenant-safe relationships and constraints.
- Review all migrations.
- Avoid destructive migrations without explicit approval and a recovery plan.
- Verify migration compatibility with supported database environments.
- Never run development tests against production databases.
- Do not modify production data.

## 7. API and frontend requirements

- Preserve existing API contracts unless a breaking change is approved.
- Maintain `/api/page/` compatibility.
- Keep presentation separate from business authorization.
- Do not rely on frontend visibility as a security control.
- Use validated environment configuration instead of hardcoded deployment-specific values.
- Preserve mobile-first and accessible user interfaces.

## 8. Testing requirements

Every implementation milestone must include appropriate automated verification.

Test relevant:

- Successful operations.
- Invalid inputs.
- Unauthorized access.
- Cross-tenant access.
- Inactive or revoked identities.
- Unknown capabilities.
- Resource and operation restrictions.
- Existing functionality and API contracts.

Run the relevant targeted tests and the complete regression suite.

Verify PostgreSQL and SQLite where applicable.

For frontend changes, run the relevant lint, type and build checks supported by the repository.

Do not delete, skip or weaken existing tests to conceal regressions.

Report actual results. Never claim that a test passed unless it was executed successfully or explicitly reported by the project owner. Distinguish these sources of evidence.

## 9. Git and release safety

- Work on the approved development branch.
- Preserve unrelated user modifications.
- Do not discard uncommitted work.
- Do not commit or push without approval.
- Do not merge into main without explicit approval.
- Do not deploy to production without explicit approval.
- Do not force-push or rewrite shared Git history without explicit approval.

## 10. Implementation reporting

After each milestone, report:

1. Milestone objective.
2. Files created, modified or removed.
3. Implementation decisions and reasons.
4. Security and architecture impact.
5. Database and API impact.
6. Commands executed.
7. Actual test results.
8. Known limitations and unresolved risks.
9. Rollback instructions.
10. Recommended next action.

Provide enough technical explanation for the project owner to understand, maintain and extend the implementation.

## 11. Supporting engineering documentation

Follow:

- `docs/engineering/Development_Workflow_V2.md`
- `docs/engineering/Milestone_Acceptance_Checklist.md`

## 12. Completion policy

A milestone is not complete merely because code has been written.

Completion requires implementation, verification, source review, documentation and project-owner acceptance.

Production readiness requires separate deployment and runtime verification.

## 13. Documentation evolution and architectural improvement

The existing repository originated as an MVP. Existing code and documentation must not be treated as permanently correct or immutable.

Agents may propose and, within an approved milestone, implement necessary improvements to source code, documentation, technical specifications and implementation guides.

Follow these rules:

- Treat documentation as a living engineering resource.
- Correct outdated, inaccurate or incomplete documentation.
- Keep implementation documentation consistent with verified source code.
- Preserve historical decisions and important architecture records.
- Review references before replacing, moving or removing existing documents.
- Do not silently change approved architecture contracts.
- Obtain explicit approval for material architectural changes.
- Distinguish implemented functionality from proposed, deferred and future functionality.
- Record architectural gaps as actionable implementation backlog items.
- Do not claim that a documented target architecture has already been implemented.

Design for future extensibility without prematurely implementing hypothetical requirements.

Avoid unnecessary abstractions, database models, services, dependencies and infrastructure.

Prefer the simplest implementation that satisfies current approved requirements while respecting architecture boundaries and documented future constraints.

Documentation may be created or updated before implementation when necessary to define a coherent milestone. After implementation, reconcile documentation with actual source code and verification evidence.