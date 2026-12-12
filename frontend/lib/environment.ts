
/**
 * Divisha Business OS
 *
 * Frontend environment configuration.
 *
 * Milestone: M01-01D
 *
 * Responsibilities:
 * - Validate Django API origin.
 * - Separate local and hosted environments.
 * - Reject insecure hosted configuration.
 * - Prevent sensitive configuration disclosure.
 *
 * Pure configuration validation.
 * This module must not access process.env directly.
 * Server environment access belongs in server-environment.ts.
 */


// ============================================================
// 1. Environment configuration contract
// ============================================================

type FrontendEnvironment = Readonly<{
  DJANGO_API_ORIGIN?: string;
  DIVISHA_LOCAL?: string;
  DIVISHA_LOCAL_DOMAIN?: string;
  NODE_ENV?: string;
  VERCEL?: string;
  VERCEL_ENV?: string;
}>;


// ============================================================
// 2. Safe configuration errors
// ============================================================

function configurationError(message: string): never {
  throw new Error(
    `Divisha frontend configuration: ${message}`
  );
}


// ============================================================
// 3. Local environment detection
// ============================================================

export function isLocalEnvironment(
  environment: FrontendEnvironment,
): boolean {
  const localFlag = environment.DIVISHA_LOCAL;

  if (
    localFlag !== undefined &&
    localFlag !== "0" &&
    localFlag !== "1"
  ) {
    configurationError(
      "DIVISHA_LOCAL must be either 0 or 1."
    );
  }

  const isVercel =
    environment.VERCEL === "1" ||
    Boolean(environment.VERCEL_ENV);

  if (isVercel) {
    if (localFlag === "1") {
      configurationError(
        "DIVISHA_LOCAL=1 is not permitted on Vercel."
      );
    }

    return false;
  }

  if (localFlag !== undefined) {
    return localFlag === "1";
  }

  return environment.NODE_ENV === "development";
}


// ============================================================
// 3A. Local development domain configuration
// ============================================================

export function validateLocalDomain(
  environment: FrontendEnvironment,
): string {
  const rawDomain =
    environment.DIVISHA_LOCAL_DOMAIN ?? "localhost";

  const domain = rawDomain.toLowerCase();

  const validDomain =
    domain.length <= 253 &&
    domain.split(".").every(
      (label) =>
        /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/
          .test(label),
    );

  if (!validDomain) {
    configurationError(
      "DIVISHA_LOCAL_DOMAIN must be a valid hostname."
    );
  }

  // Permit localhost or a reserved development domain.
  // Do not permit arbitrary public domains or IP addresses.

  if (
    domain !== "localhost" &&
    !domain.endsWith(".localhost") &&
    !domain.endsWith(".test")
  ) {
    configurationError(
      "DIVISHA_LOCAL_DOMAIN must use localhost or a reserved .test domain."
    );
  }

  return domain;
}


// ============================================================
// 4. Local HTTP hostname validation
// ============================================================

function isLoopbackHostname(
  hostname: string,
): boolean {
  return (
    hostname === "localhost" ||
    hostname === "127.0.0.1" ||
    hostname === "[::1]"
  );
}


// ============================================================
// 5. API origin validation
// ============================================================

export function validateDjangoApiOrigin(
  environment: FrontendEnvironment,
): string {
  const local = isLocalEnvironment(environment);

  const rawOrigin = environment.DJANGO_API_ORIGIN;

  if (!rawOrigin || !rawOrigin.trim()) {
    configurationError(
      "DJANGO_API_ORIGIN is required."
    );
  }

  // Reject whitespace, control characters and backslashes.

  if (/[\s\u0000-\u001f\u007f\\]/u.test(rawOrigin)) {
    configurationError(
      "DJANGO_API_ORIGIN contains invalid characters."
    );
  }

  // Require an explicit HTTP or HTTPS origin.
  // Reject paths, queries, fragments and URL credentials
  // before URL normalization can hide malformed input.

  if (
    !/^https?:\/\/[^/?#@\\]+\/?$/i.test(rawOrigin)
  ) {
    configurationError(
      "DJANGO_API_ORIGIN must be an HTTP or HTTPS origin."
    );
  }

  let origin: URL;

  try {
    origin = new URL(rawOrigin);
  } catch {
    configurationError(
      "DJANGO_API_ORIGIN is not a valid URL."
    );
  }

  // Reject unsupported protocols.

  if (
    origin.protocol !== "http:" &&
    origin.protocol !== "https:"
  ) {
    configurationError(
      "DJANGO_API_ORIGIN must use HTTP or HTTPS."
    );
  }

  // Credentials must never be embedded in the API URL.

  if (origin.username || origin.password) {
    configurationError(
      "DJANGO_API_ORIGIN must not contain credentials."
    );
  }

  // Only an origin is permitted, not an endpoint URL.

  if (
    origin.pathname !== "/" ||
    origin.search ||
    origin.hash
  ) {
    configurationError(
      "DJANGO_API_ORIGIN must not contain a path, query or fragment."
    );
  }

  // Require a hostname.

  if (!origin.hostname) {
    configurationError(
      "DJANGO_API_ORIGIN must contain a hostname."
    );
  }

  // Reject invalid or ambiguous authority syntax.

  const authority = rawOrigin
    .replace(/^https?:\/\//i, "")
    .replace(/\/$/, "");

  if (
    authority.endsWith(":") ||
    authority.includes("%")
  ) {
    configurationError(
      "DJANGO_API_ORIGIN contains an invalid authority."
    );
  }

  // Reject port zero.

  if (origin.port === "0") {
    configurationError(
      "DJANGO_API_ORIGIN contains an invalid port."
    );
  }

  // Validate ordinary DNS hostnames.
  // URL parsing handles IPv6 syntax.

  if (!origin.hostname.startsWith("[")) {
    const hostname = origin.hostname;

    const validHostname =
      hostname.length <= 253 &&
      hostname.split(".").every(
        (label) =>
          /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/i
            .test(label),
      );

    if (!validHostname) {
      configurationError(
        "DJANGO_API_ORIGIN contains an invalid hostname."
      );
    }
  }

  // Hosted environments must use HTTPS.

  if (!local && origin.protocol !== "https:") {
    configurationError(
      "DJANGO_API_ORIGIN must use HTTPS in hosted environments."
    );
  }

  // Local HTTP is restricted to loopback addresses.

  if (
    origin.protocol === "http:" &&
    !isLoopbackHostname(origin.hostname)
  ) {
    configurationError(
      "Local HTTP API origins must use a loopback hostname."
    );
  }

  // Return the normalized origin without a trailing slash.

  return origin.origin;
}
