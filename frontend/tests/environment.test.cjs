
const { test } = require('node:test');
const assert = require('node:assert/strict');
const {
  validateDjangoApiOrigin,
  isLocalEnvironment,
  validateLocalDomain,
} = require('../lib/environment.ts');

const hosted = { NODE_ENV: 'production' };
const local = { ...hosted, DIVISHA_LOCAL: '1' };
const https = 'https://api.example.test';

function validate(origin, environment = hosted) {
  return validateDjangoApiOrigin({
    ...environment,
    DJANGO_API_ORIGIN: origin,
  });
}

const accepted = [
  ['hosted HTTPS', https, hosted, https],
  ['normalized HTTPS', 'HTTPS://API.EXAMPLE.TEST:443/', hosted, https],
  ['custom HTTPS port', `${https}:8443/`, hosted, `${https}:8443`],
  ['local IPv4', 'http://127.0.0.1:8000', local, 'http://127.0.0.1:8000'],
  ['local localhost', 'http://localhost:8000', local, 'http://localhost:8000'],
  ['local IPv6', 'http://[::1]:8000', local, 'http://[::1]:8000'],
  ['development default', 'http://localhost:8000', { NODE_ENV: 'development' }, 'http://localhost:8000'],
  ['Vercel HTTPS', https, { VERCEL: '1' }, https],
];

for (const [name, origin, env, expected] of accepted) {
  test(name, () => assert.equal(validate(origin, env), expected));
}

const rejected = [
  ['missing origin', undefined, hosted, /is required/],
  ['blank origin', ' ', hosted, /is required/],
  ['hosted HTTP', 'http://localhost:8000', hosted, /must use HTTPS/],
  ['local non-loopback HTTP', 'http://api.example.test', local, /loopback/],
  ['explicit local disable', 'http://localhost:8000', { NODE_ENV: 'development', DIVISHA_LOCAL: '0' }, /must use HTTPS/],
  ['Vercel local override', https, { ...local, VERCEL: '1' }, /not permitted on Vercel/],
  ['Vercel environment override', https, { ...local, VERCEL_ENV: 'preview' }, /not permitted on Vercel/],
  ['invalid local flag', https, { DIVISHA_LOCAL: 'true' }, /must be either 0 or 1/],
  ['URL credentials', 'https://user:pass@api.example.test', hosted, /HTTP or HTTPS origin/],
  ['endpoint path', `${https}/api/page/`, hosted, /HTTP or HTTPS origin/],
  ['query', `${https}?x=1`, hosted, /HTTP or HTTPS origin/],
  ['fragment', `${https}#x`, hosted, /HTTP or HTTPS origin/],
  ['unsupported scheme', 'ftp://api.example.test', hosted, /HTTP or HTTPS origin/],
  ['whitespace', ` ${https}`, hosted, /invalid characters/],
  ['backslash', `${https}\\`, hosted, /invalid characters/],
  ['empty port', `${https}:`, hosted, /invalid authority/],
  ['zero port', `${https}:0`, hosted, /invalid port/],
  ['out-of-range port', `${https}:65536`, hosted, /not a valid URL/],
  ['invalid hostname', 'https://bad_host.example.test', hosted, /invalid hostname/],
  ['encoded authority', 'https://%61pi.example.test', hosted, /invalid authority/],
];

for (const [name, origin, env, expected] of rejected) {
  test(name, () => assert.throws(() => validate(origin, env), expected));
}

test('configuration errors do not disclose supplied credentials', () => {
  const marker = 'SYNTHETIC_PRIVATE_MARKER';
  assert.throws(
    () => validate(`https://user:${marker}@api.example.test`),
    (error) => error instanceof Error &&
      error.message.startsWith('Divisha frontend configuration:') &&
      !error.message.includes(marker),
  );
});


// ============================================================
// Direct local environment policy regression tests
// R6.6.2
// ============================================================

const localPolicyCases = [
  ['default environment is hosted', {}, false],

  ['production is hosted',
    { NODE_ENV: 'production' }, false],

  ['development is local',
    { NODE_ENV: 'development' }, true],

  ['test environment is hosted',
    { NODE_ENV: 'test' }, false],

  ['explicit local mode',
    { NODE_ENV: 'production', DIVISHA_LOCAL: '1' }, true],

  ['explicit hosted mode',
    { NODE_ENV: 'development', DIVISHA_LOCAL: '0' }, false],

  ['Vercel overrides development default',
    { NODE_ENV: 'development', VERCEL: '1' }, false],

  ['Vercel preview is hosted',
    { NODE_ENV: 'development', VERCEL_ENV: 'preview' }, false],

  ['Vercel production is hosted',
    { VERCEL_ENV: 'production' }, false],

  ['Vercel explicit hosted mode',
    { VERCEL: '1', DIVISHA_LOCAL: '0' }, false],
];

for (const [name, environment, expected] of localPolicyCases) {
  test(`local policy: ${name}`, () => {
    assert.equal(
      isLocalEnvironment(environment),
      expected
    );
  });
}

const invalidLocalPolicyCases = [
  ['invalid flag',
    { DIVISHA_LOCAL: 'true' },
    /must be either 0 or 1/],

  ['empty flag',
    { DIVISHA_LOCAL: '' },
    /must be either 0 or 1/],

  ['whitespace flag',
    { DIVISHA_LOCAL: ' 1 ' },
    /must be either 0 or 1/],

  ['Vercel local override',
    { VERCEL: '1', DIVISHA_LOCAL: '1' },
    /not permitted on Vercel/],

  ['Vercel preview local override',
    { VERCEL_ENV: 'preview', DIVISHA_LOCAL: '1' },
    /not permitted on Vercel/],
];

for (const [name, environment, expected] of invalidLocalPolicyCases) {
  test(`local policy: rejects ${name}`, () => {
    assert.throws(
      () => isLocalEnvironment(environment),
      expected
    );
  });
}


// ============================================================
// R6.6.3 - Local development domain configuration tests
// ============================================================

const validLocalDomains = [
  ['default domain', undefined, 'localhost'],
  ['localhost', 'localhost', 'localhost'],
  ['uppercase localhost', 'LOCALHOST', 'localhost'],
  ['custom test domain', 'dev.test', 'dev.test'],
  ['Divisha test domain', 'divisha.test', 'divisha.test'],
  ['localhost subdomain', 'dev.localhost', 'dev.localhost'],
  ['uppercase custom domain', 'DEV.TEST', 'dev.test'],
  ['nested test domain', 'local.dev.test', 'local.dev.test'],
];

for (const [name, input, expected] of validLocalDomains) {
  test(`local domain: accepts ${name}`, () => {
    assert.equal(
      validateLocalDomain({
        DIVISHA_LOCAL_DOMAIN: input,
      }),
      expected
    );
  });
}

const invalidLocalDomains = [
  ['public domain', 'example.org'],
  ['private IP', '192.168.1.10'],
  ['URL scheme', 'https://localhost'],
  ['port', 'localhost:3000'],
  ['URL path', 'localhost/path'],
  ['empty value', ''],
  ['whitespace', ' localhost '],
  ['wildcard', '*.localhost'],
  ['prefix spoofing', 'localhost.example.org'],
  ['suffix spoofing', 'fake-localhost'],
  ['empty hostname label', 'dev..test'],
  ['leading hyphen', '-dev.test'],
  ['trailing hyphen', 'dev-.test'],
  ['underscore', 'dev_site.test'],
  ['trailing dot', 'dev.test.'],
  ['bare test suffix', 'test'],
  ['oversized label', `${'a'.repeat(64)}.test`],
  ['oversized hostname',
    `${Array(4).fill('a'.repeat(63)).join('.')}.test`],
];

for (const [name, input] of invalidLocalDomains) {
  test(`local domain: rejects ${name}`, () => {
    assert.throws(
      () =>
        validateLocalDomain({
          DIVISHA_LOCAL_DOMAIN: input,
        }),
      /DIVISHA_LOCAL_DOMAIN/
    );
  });
}

test('local domain: errors do not disclose supplied credentials', () => {
  const marker = 'synthetic-private-marker';

  assert.throws(
    () =>
      validateLocalDomain({
        DIVISHA_LOCAL_DOMAIN:
          `https://user:${marker}@localhost`,
      }),
    (error) =>
      error instanceof Error &&
      error.message.includes('DIVISHA_LOCAL_DOMAIN') &&
      !error.message.includes(marker)
  );
});



// ============================================================
// R6.6.5 - Vercel-specific API origin security regression
// ============================================================

for (const deployment of ['production', 'preview']) {
  const environment = {
    NODE_ENV: 'development',
    VERCEL_ENV: deployment,
  };

  test(`Vercel ${deployment}: accepts HTTPS origin`, () => {
    assert.equal(
      validate(https, environment),
      https
    );
  });

  test(`Vercel ${deployment}: rejects loopback HTTP origin`, () => {
    assert.throws(
      () => validate('http://127.0.0.1:8000', environment),
      /must use HTTPS/
    );
  });

  test(`Vercel ${deployment}: rejects external HTTP origin`, () => {
    assert.throws(
      () => validate('http://api.example.test', environment),
      /must use HTTPS/
    );
  });

  test(`Vercel ${deployment}: rejects missing API origin`, () => {
    assert.throws(
      () => validate(undefined, environment),
      /is required/
    );
  });

  test(`Vercel ${deployment}: rejects explicit local mode`, () => {
    assert.throws(
      () => validate(https, {
        ...environment,
        DIVISHA_LOCAL: '1',
      }),
      /not permitted on Vercel/
    );
  });

  test(`Vercel ${deployment}: local domain cannot enable HTTP`, () => {
    assert.throws(
      () => validate('http://localhost:8000', {
        ...environment,
        DIVISHA_LOCAL_DOMAIN: 'dev.test',
      }),
      /must use HTTPS/
    );
  });
}
