# Divisha Business OS — Master Architecture V2.2
**1 December 2026 | Engineering baseline | Target design, not implemented certification**

## 1. Mission and scope
Divisha is a universal, feature-driven multi-tenant business operating system. Website, commerce, ERP and CRM are optional feature families. Business types recommend defaults; tenants select entitled features; users receive scoped capabilities. Preserve Django, Django Ninja, Next.js and existing tenant records. No rewrite or promise of universal domain coverage. Industry-specific rules require domain validation.

```mermaid
flowchart TD
 A[Public website / workspace / employee and customer portals] --> B[API and UI routing]
 B --> C[Immutable context and kernel policy]
 C --> D[Feature registry and entitlement gate]
 D --> E[Module public services]
 E --> F[Module-owned relational data]
 E --> G[Outbox and shared services]
 F --> H[PostgreSQL RLS and constraints]
 G --> I[Workers and external integrations]
```

## 2. Decisions
| Area | Decision |
|---|---|
| Deployment | Modular monolith; extract only on measured need |
| Tenancy | Shared PostgreSQL, explicit tenant keys, RLS, tenant-safe relationships |
| Security | Deny by default; actor, tenant, feature, capability, resource scope |
| Features | Typed manifests, versioned dependencies, entitlement and activation separate |
| Content | Validated JSON draft and immutable published revisions |
| Transactions | Relational models, constraints, atomic services, idempotency |
| Extensions | Typed custom fields, declarative workflows, reviewed code modules |
| UI | Independent themes/layouts; capability-aware navigation; server enforcement |
| Operations | CI, backups, recovery, monitoring and migration gates from first release |

## 3. Feature portfolio
| Family | Candidate modules |
|---|---|
| Organization | Branches, departments, locations, cost centres, contacts |
| Website | Pages, sections, media, themes, navigation, SEO, revisions |
| Commercial | Catalog, pricing, CRM, quotations, sales, orders, POS, returns |
| Supply | Inventory, warehouses, batches, procurement, transfers, assets |
| People | HR, attendance, shifts, leave, payroll, employee portal |
| Finance | Double-entry accounting, billing, tax, payments, reconciliation |
| Shared | Scheduling, booking, tasks, projects, documents, notifications, workflow, reporting |
| Education | Students, guardians, admissions, classes, subjects, periods, timetable, exams, fees, library, transport, hostel |
| Facility | Client contracts, sites, staffing, stock issues, work orders, inspections, SLA, maintenance |
| Restaurant | Recipes, ingredients, kitchen tickets, tables, modifiers, delivery, wastage |
| Logistics | Fleet, trips, dispatch, shipments, tracking, proof of delivery, freight billing |
| Tour | Itineraries, departures, travellers, bookings, suppliers, vouchers |
| Other | Manufacturing, professional services, retail, construction, healthcare (separate privacy and regulatory gates) |

No feature is implicitly authorized by business type. Reuse inventory across school, restaurant and facility; reuse payroll and scheduling where semantics match. Specialized modules own specialized records. Validate each abstraction with at least two real use cases before generalizing.

## 4. Data and security
Minimal Party identity is optional; employee, student, patient and customer profiles have separate policies and tables. Do not expose sensitive relationships through shared search. Organization and location scope are independent of tenant membership. Public reads expose only published allowlisted data. Platform support is not implicit tenant access; elevated access is time-limited, reasoned and audited. See contracts for enforcement.

```mermaid
flowchart LR
 T[Tenant] --> O[Organization units and locations]
 T --> P[Minimal Party]
 P --> C[Customer profile]
 P --> E[Employee profile]
 P --> S[Student profile]
 T --> F[Tenant feature state]
 T --> W[Website revisions]
```

## 5. Content and interface
Website is an independent module. Draft content is validated against versioned schemas. Publishing atomically creates a revision and updates a live pointer; rollback selects a valid prior revision with audit. Layouts Action, Editorial and future Corporate reuse header, hero, cards and navigation. Tenant routes resolve published pages or enabled feature routes; reserved paths cannot be shadowed. Workspace menus derive from active features and scoped permissions. Tenant hostname, path and revision partition public cache; private responses are never shared. Existing `/api/page/` remains compatible during migration.

## 6. Technology and target folders
Keep existing `backend/kernel`, `tenancy`, `websites` and `frontend/templates`. Add `feature_engine`, then module apps (`organizations`, `catalog`, `inventory`, etc.) only when needed. Shared services may include events, media, workflow and reporting. Frontend adds `core`, `layouts`, `components`, `features`, `app/workspace` incrementally. Each domain app owns models, migrations, schemas, selectors, services, policies, API and tests; manifests register features. Django authentication, Ninja OpenAPI, TypeScript, PostgreSQL, S3-compatible storage; Redis/workers only when justified. GitHub Actions, Django tests, Vitest and Playwright are selected targets. Existing Vercel/PythonAnywhere demo deployment is not proof of production readiness.

## 7. Operations and localization
Production PostgreSQL mandatory before sensitive commercial workloads. SQLite remains demo-only. Use UTC instants, tenant time zones, Decimal money with currency, explicit units, locale, fiscal calendar and jurisdiction-specific tax/payroll packs. Tenant export, retention, legal hold and deletion are explicit workflows. Backups include database and media; restore drills verify both. SLO proposals: 99.9% monthly availability, RPO 15 min, RTO 4 h, p95 public read under 500 ms under a documented load. These are unvalidated targets, not SLA promises. See engineering contracts for controls.

## 8. Architecture governance
V2.2 supersedes conflicting V2.0 and V2.1 decisions, retains its vision. Record ADRs for consequential changes, owner, alternatives, consequences and verification. Separate design score, implementation conformance and production readiness. No numerical score substitutes for security gates. Junior review 71/100 and chief review 68/100 were qualitative design assessments; 95 is aspirational. See documents 02–05 for rules, contracts, AI instructions and delivery plan.

## 9. Enterprise organization and scoped features
Tenant is the subscription and primary isolation boundary, not necessarily a company. A tenant may contain multiple legal entities, business units, branches, departments, locations, cost centres and projects. Business profiles recommend features per activity, never grant access. Small tenants receive a default legal entity and business unit. Legal entity owns accounting books and statutory identity; location and cost centre are separate dimensions, not forced into a single tree.

```mermaid
flowchart TD
 T[Tenant] --> L1[Legal entity A]
 T --> L2[Legal entity B]
 L1 --> U1[School unit]
 L1 --> U2[Canteen unit]
 L2 --> U3[Facility unit]
 T --> F[Entitled and activated features]
 F --> S[Scoped operational availability]
 S --> U1
 S --> U2
 S --> U3
 T --> W[Multiple websites]
 W --> D[Verified domains and published revisions]
```

Entitlement, tenant activation, scoped availability, user authorization and release flags are independent gates. Start with tenant activation; add scoped configuration when the first multi-unit slice needs it. Website identity is separate from tenant and domain; one tenant may own multiple sites. Preserve existing URLs through migration. Public caches include site identity as well as tenant, path, locale and revision.

## 10. Enterprise transaction and integration architecture
Domain services own state machines, amendments, cancellations and reversals. Effective-dated prices, salary, fees, tax and contracts preserve historical calculation inputs. Document numbering is concurrency-safe and scoped to legal entity/document series. Identity is separate from employee/student/customer records. Invitations, revocation, MFA for privileged production accounts and scoped machine identities are required. External integrations use adapters, signed webhooks, replay protection and reconciliation. Reporting applies the same resource and field policies as operational APIs. Release flags never grant permissions. Tenant quotas protect shared capacity.

## 11. Future-ready boundaries
Use accessible responsive design (WCAG 2.2 AA target), design tokens and localization. Offline synchronization and AI gateway are deferred: no direct AI database writes, no unrestricted offline financial posting, and no external sensitive-data transfer without approved policy. Data classification, retention, encryption, key management and supply-chain controls apply across modules. See contracts for acceptance requirements.

## 12. Baseline freeze
V2.2 is the agreed initial design baseline. V2.0/V2.1 remain historical. No speculative architecture expansion; changes require an ADR with concrete need, alternatives, security/data impact and verification. Independent review and current source verification remain pending. Freeze design direction, not unresolved implementation details.
