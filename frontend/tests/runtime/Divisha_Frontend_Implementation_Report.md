# Frontend implementation report — 2026-12-11

## Scope and environment
Next.js 16.4.6, React/React DOM 19.3.1, TypeScript 5.9.3, owner Node 22.18.0/npm 11.6.4. Preserve existing templates, API contract and tenant metadata. No new dependencies.

## Changes
| File | Purpose |
|---|---|
| frontend/lib/environment.ts | Pure environment validation |
| frontend/lib/server-environment.ts | Server-only environment access |
| frontend/lib/page-contract.ts | Runtime validation of published landing/tenant payloads and URL fields |
| frontend/app/[[...slug]]/page.tsx | Validated API loading, request IDs, no-store, redirect rejection, six-second timeout, typed operational outcomes, metadata and request deduplication |
| frontend/tests/page-contract.test.cjs | 11 contract tests |
| frontend/tests/runtime/mock_api.py | Local threaded mock API |
| frontend/tests/runtime/run-tests.sh | Automated build and runtime regression |

Exact final local source must be inspected before acceptance; this report is not a patch.

## Investigation and decision
React cache() did not prevent a second API attempt on error recovery. Custom signal bypasses native Next fetch deduplication; random request ID also changes fetch options. Error rendering re-enters metadata loading. R6.3 error boundary experiment failed and was rolled back. R6.5 diagnostic WeakMap of header-object identifiers showed the same identity within tested error recovery and different identities between requests. The chosen candidate stores a Promise<PageLoadResult> in a module-level WeakMap keyed by the object returned by await headers(), never hostname or tenant ID. The promise is inserted before awaiting its result. This is intended as request-local reuse, not persistent content caching. Preserve HTTP 200/404/500, 6000ms timeout, generic errors and dynamic metadata. An initial apparent failure was invalidated because next start used a stale build; fresh build source-map evidence and subsequent tests passed.

## Open review items
- Header object identity is observed, not a documented guarantee; review framework lifecycle, retention and deployment behavior. Require regression on upgrades; do not treat tests as proof of all tenant isolation.
- Local HTTP link validator in the supplied intermediate source allowed any hostname in explicit local mode; reconcile final source and restrict to approved development domain policy if required.
- Review hardcoded canonical www.divisha.org alias, login URL coupling, registry synchronization, unknown template fallback, optional field validation, metadata and URL policy against architecture and real Django responses.
- Mock fixture template key restaurant-classic may not match actual registry; mock success does not establish real template compatibility.
- Runner checks IDs within batches, not global uniqueness across all batches; connection-refused log polling may miss late duplicate logging. Review stronger mixed/concurrent same-host failure and success cases, metadata and cleanup tests before final acceptance.
- No persistent shared cache, custom server, framework patch, reduced timeout, status masking or removed metadata as workaround. Major security exceptions require owner approval.

Future section-driven frontend, versioned CMS contracts, themes, multipage and admin/BFF are later milestones, not current scope. Django remains authoritative for authorization.
