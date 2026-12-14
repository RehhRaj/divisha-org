
# Divisha frontend runtime regression

## 1. Purpose

This test suite verifies the frontend environment policy,
published API contract, request lifecycle, tenant content
isolation, metadata and backend failure handling.

Architecture authority: Divisha Master Architecture V2.2.

Engineering milestone: M01-01D.

Documentation checkpoint: 12 December 2026.

The runtime suite uses a controlled mock API. It does not
require Django, PostgreSQL, SQLite or production credentials.

Mock runtime acceptance does not replace actual Django
integration, database security or hosted deployment acceptance.

## 2. Tested technology baseline

| Technology | Version |
|---|---|
| Node.js | 22.18.0 |
| npm | 11.6.4 |
| Next.js | 16.4.6 |
| React | 19.3.1 |
| React DOM | 19.3.1 |
| Python | 3.12.3 |
| Bash | 5.2.21 |
| OpenSSL | 3.0.13 |

These are the owner-reported tested versions, not a
universal minimum-version compatibility guarantee.

Use the repository package-lock.json when installing
frontend dependencies.

## 3. Test files

| File | Responsibility |
|---|---|
| tests/environment.test.cjs | Environment and API origin validation |
| tests/page-contract.test.cjs | Published response contract validation |
| tests/runtime/run-tests.sh | Complete runtime regression orchestration |
| tests/runtime/mock_api.py | Controlled HTTP and HTTPS mock API |
| tests/runtime/create-test-tls.sh | Temporary test certificate generation |
| tests/runtime/README.md | Execution and verification documentation |

Paths in this table are relative to frontend/.

## 4. Prerequisites

- Installed frontend lockfile dependencies.
- Node.js supporting experimental TypeScript stripping.
- npm, Python 3 and Bash.
- OpenSSL for the hosted HTTPS profile.
- Available loopback ports 8765 and 3101.
- Sufficient disk space for Next.js builds and evidence.
- No concurrently running frontend build using the same
  .next output directory.

From the repository root:

```bash
cd frontend
```

If frontend dependencies are not already installed:

```bash
npm ci
```

Check tool versions:

```bash
node --version
npm --version
python3 --version
bash --version
openssl version
```

Check existing listeners:

```bash
ss -ltnp | grep -E ':3101|:8765'
```

No matching listeners are expected.

The runner also performs its own socket availability check.

If a port is occupied, identify the owning process before
taking any action. Stop only an identified, owned process.

Do not terminate unrelated processes.

Use Bash, not sh, to execute the runtime scripts.

## 5. Permanent automated tests

Current checkpoint baseline:

| Category | Distinct tests |
|---|---:|
| Environment | 83 |
| Published API contract | 172 |
| Total | 255 |

Run environment tests independently:

```bash
node --experimental-strip-types --test \
    tests/environment.test.cjs
```

Run published API contract tests independently:

```bash
node --experimental-strip-types --test \
    tests/page-contract.test.cjs
```

Run the combined permanent suite:

```bash
node --experimental-strip-types --test \
    tests/environment.test.cjs \
    tests/page-contract.test.cjs
```

Expected checkpoint result:

- Tests: 255.
- Passed: 255.
- Failed: 0.
- Cancelled: 0.
- Skipped: 0.
- Todo: 0.

Update the documented baseline when approved permanent
tests are added or changed.

## 6. Runtime profiles

The runner accepts one optional profile argument.

| Profile | DIVISHA_LOCAL | Local domain | Mock API transport |
|---|---|---|---|
| localhost | 1 | localhost | HTTP |
| dev.test | 1 | dev.test | HTTP |
| hosted | 0 | Unset | HTTPS |

The default profile is localhost.

The hosted profile uses divisha.org as its synthetic
request hostname suffix.

All actual test connections remain on loopback.

The hosted profile does not contact the production
Divisha deployment.

No external DNS or hosts-file modification is required.

### 6.1 Localhost profile

```bash
bash tests/runtime/run-tests.sh localhost
```

Equivalent default invocation:

```bash
bash tests/runtime/run-tests.sh
```

Mock API origin:

```text
http://127.0.0.1:8765
```

### 6.2 Custom local domain profile

```bash
bash tests/runtime/run-tests.sh dev.test
```

Mock API origin:

```text
http://127.0.0.1:8765
```

This profile verifies the configured development domain
rather than assuming localhost is the only local domain.

### 6.3 Hosted HTTPS simulation

```bash
bash tests/runtime/run-tests.sh hosted
```

Mock API origin:

```text
https://127.0.0.1:8765
```

The frontend test server itself continues to listen on
HTTP loopback port 3101.

This profile verifies hosted-mode API transport and
published URL policy. It does not simulate every aspect
of the Vercel or PythonAnywhere hosting environment.

### 6.4 Complete three-profile regression

Run the profiles sequentially.

```bash
(
    set -Eeuo pipefail

    bash -n tests/runtime/run-tests.sh
    bash -n tests/runtime/create-test-tls.sh

    for profile in localhost dev.test hosted
    do
        bash tests/runtime/run-tests.sh "$profile"
    done
)
```

Do not run the profiles concurrently. They share test
ports and the frontend build directory.

Expected checkpoint baseline:

- 255 permanent tests per profile.
- 765 permanent test executions across three profiles.
- 255 distinct permanent tests.
- Three TypeScript checks.
- Three Next.js production builds.
- Three complete runtime regressions.

The runner stops on a failing command.

An interrupted execution is not a successful regression.

## 7. Environment isolation

The runner explicitly selects the environment policy
required for the chosen profile.

It clears inherited values for:

- VERCEL
- VERCEL_ENV
- NODE_TLS_REJECT_UNAUTHORIZED
- NODE_EXTRA_CA_CERTS
- NODE_OPTIONS

It sets the applicable test API origin and local-domain
configuration.

The hosted profile configures its own temporary test CA.

This prevents these inherited variables from changing
the intended test profile.

It is not a complete operating-system environment sandbox.

Never introduce production secrets into test fixtures.

## 8. Automated execution flow

```mermaid
flowchart TD
    A[Select runtime profile] --> B[Validate test ports]
    B --> C[Create evidence directory]
    C --> D{Hosted profile?}
    D -->|Yes| E[Generate temporary TLS certificates]
    D -->|No| F[Run permanent tests]
    E --> F
    F --> G[TypeScript compilation]
    G --> H[Next.js production build]
    H --> I[Start mock API]
    I --> J[Verify mock readiness]
    J --> K[Start Next.js production server]
    K --> L[Execute runtime scenarios]
    L --> M[Stop mock and test connection failure]
    M --> N[Restart mock and verify recovery]
    N --> O[Verify global API counts and request IDs]
    O --> P[Process and TLS cleanup]
    P --> Q[Retain logs and HTML evidence]
```

Failure or interruption after trap installation also
invokes the registered cleanup procedure.

## 9. Primary runtime scenarios

| Scenario | Expected HTTP status |
|---|---:|
| Valid published tenant page | 200 |
| Missing page | 404 |
| Backend failure | 500 |
| Invalid JSON | 500 |
| Invalid published contract | 500 |
| Unsafe published URL | 500 |
| Backend redirect | 500 |
| Backend timeout | 500 |

The timeout scenario must complete within the runner's
5.5 to 9 second tolerance.

The application API timeout is six seconds.

The runtime tolerance accounts for request handling
and execution overhead.

The backend redirect destination must not be requested.

## 10. Request isolation and concurrency

Each profile verifies:

- Five repeated successful requests.
- Five concurrent requests for different tenants.
- Five concurrent independent requests for one tenant.
- Five concurrent mixed success and failure requests.

The different-tenant fixtures are alpha, beta, gamma,
delta and epsilon.

The runner verifies expected tenant content and checks
for other fixture tenant markers in applicable responses.

The same-tenant scenario verifies independent requests
rather than a shared persistent content cache.

These checks establish isolation within the tested mock
frontend request lifecycle.

They do not establish database-level tenant isolation.

## 11. Landing pages and published URL policy

Expected status by profile:

| Scenario | localhost | dev.test | hosted |
|---|---:|---:|---:|
| Platform landing | 200 | 200 | 200 |
| Business landing | 200 | 200 | 200 |
| localhost HTTP landing link | 200 | 500 | 500 |
| dev.test HTTP landing link | 500 | 200 | 500 |
| External HTTP landing link | 500 | 500 | 500 |
| Spoofed local hostname | 500 | 500 | 500 |

Accepted landing responses must contain the expected
document title, visible heading and approved link.

Rejected landing responses must not expose the rejected
fixture URL or landing title.

## 12. Metadata verification

The metadata scenario verifies actual parsed HTML elements.

Assertions cover:

- Document title.
- Meta description.
- Tenant favicon URL.
- Visible page heading.
- Canonical URL policy.

Local profiles must suppress the canonical URL for the
tested development tenant.

The hosted profile expects:

```text
https://metadata.divisha.org/
```

These checks do not establish a complete SEO, browser
accessibility or client-side interaction audit.

## 13. Backend failure and recovery

The runner stops its owned mock API process and submits
a new frontend request.

Expected behavior:

- HTTP 500.
- No synthetic private marker in the response.
- Exactly one logged transport failure within the
  bounded two-second observation window.

The runner then restarts the mock API.

The recovery request must return HTTP 200, expected
fixture content and one corresponding mock API call.

## 14. Global request verification

Each completed runtime profile expects:

| Measurement | Expected |
|---|---:|
| Frontend HTTP requests | 37 |
| Received mock API calls | 36 |
| Unique UUIDv4 request IDs | 36 |
| Saved scenario HTML files | 35 |

The connection-refused request does not reach the mock API.

The connection-refused and recovery responses are checked
but are not saved as scenario HTML files by the current runner.

The runner verifies:

- Exact total mock API call count.
- Exact per-scenario call counts.
- Valid UUIDv4 request identifiers.
- Global request ID uniqueness within the profile.
- No backend redirect destination request.
- Bounded late duplicate detection.

A seven-second observation window is used before final
global request-count verification.

This is bounded regression evidence, not proof that
duplicates are impossible under every future condition.

## 15. Hosted TLS certificate lifecycle

The hosted profile automatically invokes:

```text
tests/runtime/create-test-tls.sh
```

The helper creates a temporary test CA and server
certificate using RSA 2048 and SHA-256.

Certificates have a two-day validity period.

The server certificate contains:

- DNS subject alternative name: localhost.
- IP subject alternative name: 127.0.0.1.
- Server authentication extended key usage.

The helper verifies both hostname and IP identity.

The temporary directory is restricted to mode 700.
The server private key is restricted to mode 600.

The CA signing key and intermediate generation files
are removed after successful certificate preparation.

The remaining temporary files are:

- ca.crt
- server.crt
- server.key

Node receives the temporary CA through NODE_EXTRA_CA_CERTS.

The Python readiness check verifies the certificate
using the same test CA and loopback IP identity.

The mock server uses verified HTTPS in the hosted profile.

Do not disable certificate verification.

Do not install the temporary test CA into the system
trust store.

Do not reuse these certificates in production.

The runner removes its temporary TLS directory during
normal cleanup and applicable failure cleanup.

## 16. Cleanup and interruption handling

The runner tracks the mock API and Next.js process IDs.

Its EXIT trap attempts to stop and wait for these
owned processes.

It also removes its generated TLS directory, if present.

The runner handles:

- SIGINT with exit status 130.
- SIGTERM with exit status 143.

Normal successful completion returns exit status 0.

Cleanup is not guaranteed for SIGKILL, power loss or
every possible interruption timing.

After execution, verify that the test ports are released:

```bash
ss -ltnp | grep -E ':3101|:8765'
```

Inspect any remaining listener before taking action.

Do not use broad process-killing commands.

## 17. Evidence and acceptance

The runner creates an evidence directory:

```text
/tmp/divisha-runtime.XXXXXX
```

The actual directory is printed at exit.

Runtime evidence includes:

- mock.log
- next.log
- Saved scenario HTML responses

The runner does not automatically save its entire
terminal output inside this directory.

Capture terminal output separately when durable
acceptance evidence is required.

Example:

```bash
(
    set -Eeuo pipefail
    umask 077

    evidence=$(mktemp -d /tmp/divisha-regression.XXXXXX)

    echo "Regression evidence: $evidence"

    for profile in localhost dev.test hosted
    do
        bash tests/runtime/run-tests.sh "$profile" \
            2>&1 | tee "$evidence/$profile.log"
    done
)
```

Expected completion marker for each profile:

```text
PASS: complete frontend runtime regression
```

Acceptance also requires successful process exit,
applicable TLS cleanup and source integrity verification.

A PASS marker alone is insufficient if execution later
fails or is interrupted.

Review logs and HTML for sensitive information before
sharing or preserving them.

Preserve relevant reviewed evidence outside /tmp before
restart or operating-system cleanup.

Do not automatically commit operational logs, private
keys or unrelated artifacts.

## 18. Build output safety

The runtime runner executes a Next.js production build
using the selected mock API origin.

This replaces the active local .next build output.

Do not deploy or reuse the mock-origin build as actual
Django integration evidence.

Before real integration:

1. Stop the owned runtime test servers.
2. Configure the actual approved environment.
3. Configure the actual Django API origin.
4. Rebuild the frontend.
5. Verify actual backend and frontend integration.

Production credentials are not required for mock tests.

## 19. Troubleshooting

| Symptom | Required investigation |
|---|---|
| Port unavailable | Inspect existing listeners and ownership |
| Invalid runtime profile | Use localhost, dev.test or hosted |
| Missing dependencies | Verify lockfile installation |
| Permanent test failure | Inspect the failed assertion |
| TypeScript failure | Review interface and consumer consistency |
| Production build failure | Inspect build output and configuration |
| HTTPS readiness failure | Inspect certificate generation and verification |
| Timeout outside tolerance | Inspect request lifecycle and system load |
| Unexpected API count | Inspect request deduplication and recovery |
| Tenant marker mismatch | Investigate request isolation immediately |
| Interrupted execution | Record interruption and rerun complete profile |
| Cleanup failure | Inspect owned processes and temporary directories |

Do not weaken security checks or change expected
results merely to obtain a passing test.

## 20. Framework compatibility requirement

The current request-deduplication implementation uses
a WeakMap keyed by the Next.js headers object.

Its behavior is conditionally accepted for the tested
framework version and request lifecycle.

Run the complete applicable regression before accepting
framework upgrades or request-lifecycle modifications.

Compilation and production build success alone are
insufficient.

Review ED-R6.6.5-03 and DW-020 for the framework
compatibility requirement.

## 21. Engineering limitations

At this documentation checkpoint:

- Permanent frontend tests: 255/255 owner-reported PASS.
- Previous complete three-profile runtime regression:
  226 permanent tests per profile.
- Final three-profile regression with 255 tests:
  pending Step 8.
- Actual Django integration: pending R6.7.
- Actual hosted verification: pending.
- Production security acceptance: not granted.

The suite does not establish:

- PostgreSQL RLS enforcement.
- Database runtime role separation.
- Complete tenant authorization.
- Actual Django API compatibility.
- Actual Vercel or PythonAnywhere deployment behavior.
- Exhaustive memory-retention or garbage-collection behavior.
- Complete secret or dependency security auditing.

## 22. Related engineering records

- docs/engineering/Engineering_Disclosure_Register.md
- docs/engineering/Deferred_Work_Register.md
- docs/engineering/ED-R6.6.5-01.md
- docs/engineering/Milestone_Acceptance_Checklist.md
- docs/engineering/Development_Workflow_V2.md

Architecture V2.2 and approved milestone requirements
remain authoritative.

Update this README whenever approved changes alter
runtime profiles, fixtures, test counts, security
policies, execution procedures or acceptance criteria.
