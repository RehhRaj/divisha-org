import type { PublishedTenantSite } from '../templates/types';
export interface PublishedLanding {
  page_type: 'platform_landing' | 'business_landing';
  title: string;
  description: string;
  pricing: string;
  links: {label: string; href: string}[];
}
export type PublishedPage = PublishedTenantSite | PublishedLanding;
function record(v: unknown): v is Record<string, unknown> { return typeof v === 'object' && v !== null && !Array.isArray(v); }
function strings(v: Record<string, unknown>, keys: string[]) { return keys.every(k => typeof v[k] === 'string'); }


function https(v: unknown): boolean {
  // 1. Validate basic URL syntax.
  if (
    typeof v !== "string" ||
    !/^https:\/\//i.test(v) ||
    /[\s\\\u0000-\u001f\u007f]/u.test(v)
  ) {
    return false;
  }

  // 2. Validate the original authority before URL normalization.
  const authorityMatch =
    /^https:\/\/([^/?#]+)(?:[/?#]|$)/i.exec(v);

  if (!authorityMatch) {
    return false;
  }

  const authority = authorityMatch[1];

  if (
    authority.includes("@") ||
    authority.includes("%") ||
    authority.endsWith(":")
  ) {
    return false;
  }

  try {
    // 3. Validate protocol, credentials, hostname and port.
    const u = new URL(v);

    if (
      u.protocol !== "https:" ||
      u.username ||
      u.password ||
      !u.hostname ||
      u.port === "0"
    ) {
      return false;
    }

    // 4. IPv6 syntax is validated by the URL parser.
    if (u.hostname.startsWith("[")) {
      return u.hostname.endsWith("]");
    }

    // 5. Validate normalized DNS hostname syntax.
    const hostname = u.hostname.toLowerCase();

    return (
      hostname.length <= 253 &&
      hostname.split(".").every(
        (label) =>
          /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/
            .test(label),
      )
    );
  } catch {
    return false;
  }
}

function optionalImage(v: unknown) { return v === null || v === '' || https(v); }


export function isPublishedPage(
  v: unknown,
  allowLocalHttp = false,
  localDomain = "localhost",
): v is PublishedPage {
  if (!record(v) || !strings(v,['title','description'])) return false;
  if ('page_type' in v) return (v.page_type === 'platform_landing' || v.page_type === 'business_landing') && typeof v.pricing === 'string' && Array.isArray(v.links) && v.links.every(l => record(l) && typeof l.label === 'string' && (
  https(l.href) ||
  (allowLocalHttp && localLink(l.href, localDomain))
));
  return strings(v,['site_name','template','business_type','hours','contact','design']) && optionalImage(v.story_image_url) && optionalImage(v.favicon_url) && optionalImage(v.hero_image_url) && (v.whatsapp_url === null || (typeof v.whatsapp_url === 'string' && /^https:\/\/wa\.me\/\d+$/.test(v.whatsapp_url))) && Array.isArray(v.offerings) && v.offerings.every(o => record(o) && strings(o,['name','detail']) && optionalImage(o.image_url)) && (v.presentation === null || (record(v.presentation) && strings(v.presentation,['layout','palette']))) && (v.navigation === null || (record(v.navigation) && strings(v.navigation,['style','announcement']) && optionalImage(v.navigation.logo_url) && typeof v.navigation.mobile_bottom_bar === 'boolean' && Array.isArray(v.navigation.links) && v.navigation.links.every(l => record(l) && typeof l.label === 'string' && typeof l.href === 'string' && /^#(?:home|offerings|about|contact|hours)$/.test(l.href))));
}



function localLink(
  v: unknown,
  localDomain: string,
): boolean {
  // 1. Validate basic URL syntax.
  if (
    typeof v !== "string" ||
    !/^http:\/\//i.test(v) ||
    /[\s\\\u0000-\u001f\u007f]/u.test(v)
  ) {
    return false;
  }

  // 2. Validate the original authority before URL normalization.
  const authorityMatch =
    /^http:\/\/([^/?#]+)(?:[/?#]|$)/i.exec(v);

  if (!authorityMatch) {
    return false;
  }

  const authority = authorityMatch[1];

  if (
    authority.includes("@") ||
    authority.includes("%") ||
    authority.endsWith(":")
  ) {
    return false;
  }

  try {
    // 3. Parse the URL and validate protocol and port.
    const u = new URL(v);

    if (
      u.protocol !== "http:" ||
      u.username ||
      u.password ||
      !u.hostname ||
      u.port === "0"
    ) {
      return false;
    }

    // 4. Validate hostname syntax.
    const hostname = u.hostname.toLowerCase();

    const validHostname =
      hostname.length <= 253 &&
      hostname.split(".").every(
        (label) =>
          /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/
            .test(label),
      );

    if (!validHostname) {
      return false;
    }

    // 5. Enforce the configured development domain boundary.
    return (
      hostname === localDomain ||
      hostname.endsWith(`.${localDomain}`)
    );
  } catch {
    return false;
  }
}
