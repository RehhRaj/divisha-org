#!/usr/bin/env bash
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.."




# Select an explicitly supported runtime test profile.
if [ "$#" -gt 1 ]; then
    echo "Only one runtime test profile is allowed" >&2
    exit 1
fi

profile="${1:-localhost}"

# Prevent inherited environment settings from weakening
# or changing the intended test profile.
unset VERCEL VERCEL_ENV
unset NODE_TLS_REJECT_UNAUTHORIZED
unset NODE_EXTRA_CA_CERTS
unset NODE_OPTIONS

export TEST_RUNTIME_PROFILE="$profile"

case "$profile" in
    localhost|dev.test)
        export DIVISHA_LOCAL=1
        export DIVISHA_LOCAL_DOMAIN="$profile"
        export TEST_HOST_SUFFIX="$profile"
        export DJANGO_API_ORIGIN=http://127.0.0.1:8765
        ;;
    hosted)
        export DIVISHA_LOCAL=0
        unset DIVISHA_LOCAL_DOMAIN
        export TEST_HOST_SUFFIX=divisha.org
        export DJANGO_API_ORIGIN=https://127.0.0.1:8765
        ;;
    *)
        echo "Invalid runtime test profile (allowed: localhost, dev.test, hosted)" >&2
        exit 1
        ;;
esac

echo "Runtime test profile: $profile"






# Check whether both test ports can accept a new listener.
# Match normal server address reuse without enabling port sharing.
python3 - <<'PY'
import errno
import socket

for port in (8765, 3101):
    with socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM,
    ) as sock:

        sock.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_REUSEADDR,
            1,
        )

        try:
            sock.bind(('127.0.0.1', port))
            sock.listen(1)

        except OSError as exc:
            error_name = errno.errorcode.get(
                exc.errno,
                'UNKNOWN',
            )

            raise SystemExit(
                f'Port {port} unavailable ({error_name}); '
                'inspect existing sockets before retrying.'
            ) from None

        print(f'PASS: Test port {port} available')
PY






logs=$(mktemp -d /tmp/divisha-runtime.XXXXXX)

mock_pid=
next_pid=
tls_dir=

cleanup() {
    local result=$?

    for pid in "$next_pid" "$mock_pid"; do
        if [[ -n "$pid" ]]; then
            kill "$pid" 2>/dev/null || true
            wait "$pid" 2>/dev/null || true
        fi
    done

    if [[ -n "$tls_dir" ]]; then
        if rm -rf -- "$tls_dir"; then
            echo "PASS: Temporary TLS directory removed"
        else
            echo "FAIL: Temporary TLS cleanup" >&2
            result=1
        fi
    fi

    echo "Logs: $logs"

    return "$result"
}

trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

# Generate certificates only for the hosted HTTPS profile.
if [[ "$profile" == "hosted" ]]; then
    tls_dir=$(bash tests/runtime/create-test-tls.sh)

    export NODE_EXTRA_CA_CERTS="$tls_dir/ca.crt"
    export TEST_TLS_CA_FILE="$tls_dir/ca.crt"

    echo "PASS: Fresh hosted TLS certificates generated"
else
    unset TEST_TLS_CA_FILE
fi








# Verify environment security and published-page contracts.
node --experimental-strip-types --test \
    tests/environment.test.cjs \
    tests/page-contract.test.cjs
./node_modules/.bin/tsc --noEmit
npm run build


start_mock() {
    if [[ "$profile" == "hosted" ]]; then
        python3 -u tests/runtime/mock_api.py \
            --tls-cert "$tls_dir/server.crt" \
            --tls-key "$tls_dir/server.key" \
            >>"$logs/mock.log" 2>&1 &

        mock_pid=$!
    else
        python3 -u tests/runtime/mock_api.py \
            >>"$logs/mock.log" 2>&1 &

        mock_pid=$!
    fi
}





ready() {
    python3 - "$1" "$2" <<'PY'
import os
import socket
import ssl
import sys
import time

port, pid = map(int, sys.argv[1:])

use_tls = (
    port == 8765
    and os.environ['TEST_RUNTIME_PROFILE'] == 'hosted'
)

context = None

if use_tls:
    context = ssl.create_default_context(
        cafile=os.environ['TEST_TLS_CA_FILE']
    )

for _ in range(200):
    os.kill(pid, 0)

    try:
        with socket.create_connection(
            ('127.0.0.1', port),
            timeout=0.5,
        ) as connection:

            if use_tls:
                with context.wrap_socket(
                    connection,
                    server_hostname='127.0.0.1',
                ) as secure_connection:

                    print(
                        'PASS: Verified HTTPS readiness, '
                        + secure_connection.version()
                    )

            break

    except ssl.SSLCertVerificationError:
        raise SystemExit(
            'FAIL: Mock API certificate verification'
        )

    except (OSError, TimeoutError):
        time.sleep(0.1)

else:
    raise SystemExit(f'Port {port} not ready')
PY
}


start_mock
ready 8765 "$mock_pid"
./node_modules/.bin/next start --hostname 127.0.0.1 --port 3101 >"$logs/next.log" 2>&1 & next_pid=$!
ready 3101 "$next_pid"
python3 - "$logs" <<'PY'
import concurrent.futures as cf
import http.client, pathlib, sys, time, re, uuid
from html.parser import HTMLParser
import os

runtime_profile = os.environ['TEST_RUNTIME_PROFILE']
local_domain = os.environ.get('DIVISHA_LOCAL_DOMAIN')
host_suffix = os.environ['TEST_HOST_SUFFIX']


p=pathlib.Path(sys.argv[1]); log=p/'mock.log'
def check(ok,msg):
    if not ok: raise RuntimeError(msg)
def entries():
    return re.findall(r'^scenario=(\S+) request_id=(\S+)$',log.read_text(),re.M)
def request(host,status,label):
    c=http.client.HTTPConnection('127.0.0.1',3101,timeout=20); start=time.monotonic()
    try:
        c.request('GET','/',headers={'Host': f'{host}.{host_suffix}:3101'}); r=c.getresponse(); body=r.read().decode('utf-8'); elapsed=time.monotonic()-start
        check(r.status==status,f'{label}: expected {status}, got {r.status}')
    finally: c.close()
    (p/(label+'.html')).write_text(body)
    check('DIVISHA_SYNTHETIC_PRIVATE_MARKER' not in body,label+': private marker leaked')
    print(f'PASS {label}: HTTP {status}, {elapsed:.3f}s',flush=True)
    return body,elapsed
def counts(before,hosts):
    rows=entries()[before:]; check(sorted(h for h,_ in rows)==sorted(hosts),f'Unexpected API calls: {rows}')
    ids=[i for _,i in rows]; check(len(set(ids))==len(ids),'Duplicate request IDs')
    for i in ids: uuid.UUID(i)
for host,status in [('success',200),('missing',404),('failure',500),('invalid-json',500),('invalid-contract',500),('unsafe-url',500),('redirect',500),('timeout',500)]:
    n=len(entries()); body,t=request(host,status,host); counts(n,[host])
    if host=='success': check('Mock Website - success' in body,'Missing success content')
    if host=='timeout': check(5.5<=t<=9,f'Timeout outside tolerance: {t}')
n=len(entries())
for i in range(5): request('success',200,f'repeat-{i}')
counts(n,['success']*5)
hosts=['alpha','beta','gamma','delta','epsilon']; n=len(entries())
with cf.ThreadPoolExecutor(max_workers=5) as pool:
    results=list(pool.map(lambda h: request(h,200,h),hosts))
counts(n,hosts)
for h,(body,_) in zip(hosts,results):
    check('Mock Website - '+h in body,'Missing own content: '+h)
    for other in hosts:
        if other!=h: check('Mock Website - '+other not in body,'Cross-tenant content: '+h)
print('PASS concurrent tenant isolation')

# Independent concurrent requests for the same tenant.
n = len(entries())

with cf.ThreadPoolExecutor(max_workers=5) as pool:
    same_results = list(
        pool.map(
            lambda i: request(
                'success',
                200,
                f'same-tenant-{i}',
            ),
            range(5),
        )
    )

counts(n, ['success'] * 5)

for body, _ in same_results:
    check(
        'Mock Website - success' in body,
        'Same-tenant request returned incorrect content',
    )

print('PASS concurrent same-tenant request isolation')
# Concurrent successful and failed requests must remain isolated.
mixed_cases = [
    ('alpha', 200),
    ('failure', 500),
    ('beta', 200),
    ('missing', 404),
    ('invalid-json', 500),
]

n = len(entries())

with cf.ThreadPoolExecutor(max_workers=5) as pool:
    mixed_results = list(
        pool.map(
            lambda case: request(
                case[0],
                case[1],
                f'mixed-{case[0]}',
            ),
            mixed_cases,
        )
    )

counts(n, [host for host, _ in mixed_cases])

for (host, status), (body, _) in zip(
    mixed_cases,
    mixed_results,
):
    if status == 200:
        check(
            f'Mock Website - {host}' in body,
            f'Missing own content: {host}',
        )

    for other, other_status in mixed_cases:
        if other_status == 200 and other != host:
            check(
                f'Mock Website - {other}' not in body,
                f'Mixed request content leak: {host}',
            )

print('PASS mixed success/failure request isolation')

# Parse actual HTML elements rather than serialized framework data.
class DocumentParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.titles = []
        self.descriptions = []
        self.icons = []
        self.canonicals = []
        self.links = []
        self.headings = []
        self.capture = None
        self.buffer = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)

        if tag in ('title', 'h1'):
            self.capture = tag
            self.buffer = []

        if tag == 'meta':
            if attrs.get('name') == 'description':
                self.descriptions.append(
                    attrs.get('content', '')
                )

        if tag == 'link':
            rel = attrs.get('rel', '').lower().split()

            if 'icon' in rel:
                self.icons.append(attrs.get('href', ''))

            if 'canonical' in rel:
                self.canonicals.append(
                    attrs.get('href', '')
                )

        if tag == 'a':
            self.links.append(attrs.get('href', ''))

    def handle_data(self, data):
        if self.capture:
            self.buffer.append(data)

    def handle_endtag(self, tag):
        if tag == self.capture:
            value = ''.join(self.buffer).strip()

            if tag == 'title':
                self.titles.append(value)

            if tag == 'h1':
                self.headings.append(value)

            self.capture = None
            self.buffer = []


def parse_document(body):
    document = DocumentParser()
    document.feed(body)
    document.close()
    return document


# Verify platform and business landing pages and URL policy.
landing_cases = [
    (
        'platform-landing',
        200,
        'https://restau.divisha.org/',
    ),
    (
        'business-landing',
        200,
        'https://demo-restau.divisha.org/',
    ),
    (
    'local-landing',
    200 if local_domain == 'localhost' else 500,
    'http://restau.localhost:3000/',
    ),
    (
    'custom-landing',
    200 if local_domain == 'dev.test' else 500,
    'http://restau.dev.test:3000/',
    ),
    (
        'external-http',
        500,
        'http://example.org/',
    ),
    (
        'spoofed-local',
        500,
        'http://restau.localhost.example.org/',
    ),
]

for host, status, href in landing_cases:
    n = len(entries())

    body, _ = request(host, status, host)

    counts(n, [host])

    document = parse_document(body)

    if status == 200:
        expected_title = f'Mock Landing - {host}'

        check(
            expected_title in document.titles,
            f'Incorrect landing metadata: {host}',
        )

        check(
            expected_title in document.headings,
            f'Incorrect landing heading: {host}',
        )

        check(
            href in document.links,
            f'Missing approved landing link: {host}',
        )

    else:
        check(
            href not in body,
            f'Rejected URL leaked into response: {host}',
        )

        check(
            f'Mock Landing - {host}' not in body,
            f'Rejected landing content leaked: {host}',
        )

print(f'PASS landing rendering and URL policy: {runtime_profile}')

# Verify tenant metadata and visible content consistency.
n = len(entries())

body, _ = request('metadata', 200, 'metadata')

counts(n, ['metadata'])

document = parse_document(body)

check(
    document.titles == ['Divisha Metadata Test Title'],
    f'Unexpected document titles: {document.titles}',
)

check(
    document.descriptions == [
        'Divisha Metadata Test Description'
    ],
    'Incorrect metadata description',
)

check(
    'https://example.org/divisha-test-favicon.ico'
    in document.icons,
    'Incorrect tenant favicon',
)

check(
    'Divisha Metadata Test Title' in document.headings,
    'Metadata and visible heading mismatch',
)


if runtime_profile == 'hosted':
    expected_canonical = f'https://metadata.{host_suffix}/'

    check(
        document.canonicals == [expected_canonical],
        f'Unexpected hosted canonical URL: {document.canonicals}',
    )

    print('PASS hosted canonical URL')

else:
    check(
        not document.canonicals,
        (
            'Unexpected canonical URL for development tenant: '
            f'{document.canonicals}'
        ),
    )

    print('PASS development canonical suppression')


print('PASS tenant metadata and content consistency')

check('/unexpected/' not in log.read_text(),'Backend redirect followed')
PY
kill "$mock_pid"; wait "$mock_pid" 2>/dev/null || true; mock_pid=
python3 - "$logs" <<'PY'
import os
import pathlib,http.client,sys,time
p=pathlib.Path(sys.argv[1]); log=p/'next.log'; before=len(log.read_bytes())
c=http.client.HTTPConnection('127.0.0.1',3101,timeout=15)
c.request('GET','/',headers={'Host': (f"success.{os.environ['TEST_HOST_SUFFIX']}:3101")}); r=c.getresponse(); body=r.read(); c.close()
if r.status!=500 or b'DIVISHA_SYNTHETIC_PRIVATE_MARKER' in body: raise SystemExit('FAIL connection refused')

# Observe the complete bounded window instead of stopping
# immediately after the first transport failure.
deadline = time.monotonic() + 2.0

while time.monotonic() < deadline:
    new = log.read_bytes()[before:]

    if new.count(b'django_failure=transport') > 1:
        raise SystemExit(
            'FAIL duplicate transport attempts'
        )

    time.sleep(0.1)

new = log.read_bytes()[before:]

if new.count(b'django_failure=transport') != 1:
    raise SystemExit(
        'FAIL transport attempt count'
    )

print('PASS connection refused: HTTP 500, one logged transport failure')
PY
start_mock
ready 8765 "$mock_pid"
python3 - "$logs" <<'PY'
import os
import pathlib,http.client,sys
p=pathlib.Path(sys.argv[1]); log=p/'mock.log'; before=len(log.read_bytes())
c=http.client.HTTPConnection('127.0.0.1',3101,timeout=15)
c.request('GET','/',headers={'Host': (f"success.{os.environ['TEST_HOST_SUFFIX']}:3101")}); r=c.getresponse(); body=r.read(); c.close()
if r.status!=200 or b'Mock Website - success' not in body or log.read_bytes()[before:].count(b'scenario=success request_id=')!=1: raise SystemExit('FAIL recovery')
print('PASS backend recovery')
PY
# Final global request-count and request-ID verification.
python3 - "$logs" <<'PY'
import pathlib
import sys
import time
import re
import uuid
from collections import Counter

p = pathlib.Path(sys.argv[1])
log = p / 'mock.log'


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def entries():
    return re.findall(
        r'^scenario=(\S+) request_id=(\S+)$',
        log.read_text(),
        re.M,
    )


expected = Counter([
    'success',
    'missing',
    'failure',
    'invalid-json',
    'invalid-contract',
    'unsafe-url',
    'redirect',
    'timeout',
])

# Sequential and same-tenant requests.
expected.update(['success'] * 10)

# Different-tenant concurrency.
expected.update([
    'alpha',
    'beta',
    'gamma',
    'delta',
    'epsilon',
])

# Mixed success/failure concurrency.
expected.update([
    'alpha',
    'failure',
    'beta',
    'missing',
    'invalid-json',
])

# Backend recovery.
expected.update(['success'])

# Landing, URL policy and metadata verification.
expected.update([
    'platform-landing',
    'business-landing',
    'local-landing',
    'custom-landing',
    'external-http',
    'spoofed-local',
    'metadata',
])

expected_total = sum(expected.values())

# Allow time for delayed duplicate attempts to appear.
time.sleep(7)

rows = entries()
actual = Counter(host for host, _ in rows)

check(
    len(rows) == expected_total,
    f'Expected {expected_total} API calls, got {len(rows)}',
)

check(
    actual == expected,
    f'Unexpected scenario counts: {actual}',
)

request_ids = [request_id for _, request_id in rows]

# Normalize UUIDs before checking uniqueness.
parsed_ids = [
    uuid.UUID(request_id)
    for request_id in request_ids
]

check(
    all(request_id.version == 4 for request_id in parsed_ids),
    'Non-v4 request ID detected',
)

check(
    len(set(parsed_ids)) == expected_total,
    'Duplicate API request IDs detected globally',
)

check(
    '/unexpected/' not in log.read_text(),
    'Backend redirect followed',
)

print(f'PASS global API request count: {expected_total}')
print(f'PASS global unique request IDs: {len(set(parsed_ids))}')
print('PASS global scenario counts')
print('PASS bounded late duplicate detection')
print('PASS final redirect rejection verification')
PY
echo 'PASS: complete frontend runtime regression'
