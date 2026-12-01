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
