
/**
 * Server-only environment configuration.
 *
 * Centralizes access to runtime environment variables
 * and exposes validated configuration to server consumers.
 */

import "server-only";

import {
  isLocalEnvironment,
  validateDjangoApiOrigin,
  validateLocalDomain,
} from "./environment";


// ============================================================
// 1. Read server environment
// ============================================================

function readServerEnvironment() {
  return {
    DJANGO_API_ORIGIN: process.env.DJANGO_API_ORIGIN,
    DIVISHA_LOCAL: process.env.DIVISHA_LOCAL,
    DIVISHA_LOCAL_DOMAIN: process.env.DIVISHA_LOCAL_DOMAIN,
    NODE_ENV: process.env.NODE_ENV,
    VERCEL: process.env.VERCEL,
    VERCEL_ENV: process.env.VERCEL_ENV,
  };
}


// ============================================================
// 2. Server-side Django API configuration
// ============================================================

export function getDjangoApiOrigin(): string {
  return validateDjangoApiOrigin(readServerEnvironment());
}


// ============================================================
// 3. Server-side local environment policy
// ============================================================

export function isLocalServerEnvironment(): boolean {
  return isLocalEnvironment(readServerEnvironment());
}


// ============================================================
// 4. Published page URL security policy
// ============================================================

export function getPublishedPageUrlPolicy(): Readonly<{
  allowLocalHttp: boolean;
  localDomain: string;
}> {
  const environment = readServerEnvironment();

  const allowLocalHttp = isLocalEnvironment(environment);

  return {
    allowLocalHttp,
    localDomain: allowLocalHttp
      ? validateLocalDomain(environment)
      : "localhost",
  };
}
