# Divisha Engineering Constitution V2.2
**Normative rules. MUST means release-blocking unless a documented, time-limited exception is approved; tenant isolation and critical integrity cannot be waived.**

| ID | Mandatory rule | Evidence / fitness check |
|---|---|---|
| C01 | Resolve tenant from verified domain or authorized selection; never trust arbitrary client tenant ID | Host spoof and membership tests |
| C02 | Immutable request context; explicit actor and effective identity | Frozen context tests; no mutable global tenant |
| C03 | Authenticate separately from authorization; deny unknown action | Negative permission matrix |
| C04 | Enforce feature, entitlement, capability and resource scope on server | Direct API/service bypass tests |
| C05 | Every tenant-owned query and write scoped; PostgreSQL RLS as defence in depth | Runtime-role raw SQL leak tests |
| C06 | Tenant-safe FK and uniqueness constraints | Cross-tenant relation rejection tests |
| C07 | Support access time-limited, justified and audited | Expiry, escalation and restricted-action tests |
| C08 | Module owns writes; approved public contracts only | Import-linter and code review |
| C09 | Register manifests before activation; validate dependency graph and versions | Registry tests |
| C10 | Activation atomic and idempotent; disable preserves data | Concurrent and rollback tests |
| C11 | Validate before persistence; DB constraints protect invariants | Invalid input and direct-write tests |
| C12 | Financial posting balanced and immutable; reverse rather than edit | Ledger and period lock tests |
| C13 | Stock movement ledger and concurrency-safe reservation | Parallel issue and reconciliation tests |
| C14 | Sensitive profiles separate; least privilege, redaction | Field and relationship disclosure tests |
| C15 | No tenant executable code; bounded declarative customization | DSL rejection and resource limits |
| C16 | Version contracts, content, workflow definitions and events | Compatibility and rollback tests |
| C17 | Outbox atomic with business write; consumers idempotent | Crash/retry/duplicate tests |
| C18 | Audit important actions; no secrets in logs | Audit coverage and redaction tests |
| C19 | Cache and background jobs tenant-scoped | Cache collision and worker context tests |
| C20 | Backward-compatible migrations and tested restore | Staging migration and recovery evidence |
| C21 | API-first, typed schemas, documented errors | OpenAPI diff and contract tests |
| C22 | Reuse only proven common semantics; no speculative framework | ADR and two-use-case review |
| C23 | Security, monitoring, backups and tests continuous | CI and release checklist |
| C24 | Preserve existing functionality and data during incremental changes | Regression suite and migration reconciliation |
| C25 | Tenant portability and lawful retention | Export, deletion and legal-hold tests |

## Kernel boundary
Kernel owns identity context, membership, authorization and security audit policy. Tenancy owns domain resolution and tenant identity. Feature engine owns entitlements and activation; it must not grant user permissions. Domain services enforce policy at entry and resource checks inside transactions where needed. API, admin, commands, workers and integrations must use the same services or explicitly reviewed maintenance paths. UI hiding is not authorization. Database roles are separate for migrations, runtime and audited maintenance. No routine superuser bypass.

## Change governance
Every change identifies affected contracts, data ownership, threat model, migrations, compatibility and rollback. CI blocks failing tests and prohibited imports. Human review covers semantic authorization and business invariants not provable by static checks. Exceptions require ADR, owner, expiry and compensating controls. No release with known critical isolation, financial or security defect. Tests must use PostgreSQL for RLS and concurrency evidence; SQLite tests cannot certify them.

## Definition of done
Manifest (if feature), schema, service policy, scoped queries, DB constraints, migration, negative tests, API contract, UI permission behavior, audit, observability, documentation and rollback evidence are required as applicable. Record commands, versions and actual results; label skipped or blocked checks. A patch applying cleanly is not a runtime test. Production readiness requires deployment and recovery evidence.

## V2.2 additional mandatory rules
| ID | Rule | Evidence |
|---|---|---|
| C26 | Tenant, legal entity and operational scope are distinct | Same-tenant wrong-entity denial tests |
| C27 | Scoped availability cannot override entitlement or authorization | Gate matrix tests |
| C28 | Website and verified domain identity separate; cache site-scoped | Multi-site routing/cache tests |
| C29 | Domain transitions validated; posted history preserved | Invalid transition and reversal tests |
| C30 | Effective-dated rules preserve historical inputs | Retroactive change regression |
| C31 | Document numbers allocated safely per series | Concurrent issuance tests |
| C32 | Identity lifecycle, revocation and privileged MFA | Invitation/session/revocation tests |
| C33 | Integration credentials scoped; webhooks verified and deduplicated | Replay and wrong-tenant tests |
| C34 | Release flags only restrict availability | Flag cannot grant permission test |
| C35 | Reports and exports preserve resource and field policy | Aggregation/export leak tests |
| C36 | Tenant resource limits and bounded jobs | Quota and load tests |
| C37 | Accessible, localized reusable UI | Keyboard, contrast and locale tests |
| C38 | Classify data; minimize disclosure and enforce retention | Classification and deletion review |
| C39 | Offline and AI actions use normal domain invariants and policy | Required before either feature ships |
| C40 | Freeze baseline; require justified ADR for material change | Review and traceability |

Rules apply when relevant functionality ships; deferred modules do not require speculative implementation. Security controls applicable to existing functionality cannot be deferred merely because a future module is planned.
