
import type { Metadata } from "next";

import { randomUUID } from "node:crypto";
import { headers } from "next/headers";
import { notFound } from "next/navigation";

import { TenantSite } from "../../templates/TenantSite";
import { isPublishedPage, type PublishedPage } from "../../lib/page-contract";

import {
  getDjangoApiOrigin,
  getPublishedPageUrlPolicy,
  isLocalServerEnvironment,
} from "../../lib/server-environment";

const DIVISHA_FAVICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%23075e51'/%3E%3Cpath fill='white' d='M9 7h6a9 9 0 0 1 0 18H9zm4 4v10h2a5 5 0 0 0 0-10z'/%3E%3C/svg%3E";

/**
 * Expected operational results from the published-page API.
 *
 * Configuration and unexpected programming errors are not
 * converted into operational failure results.
 */
type PageLoadResult =
  | {
      kind: "success";
      page: PublishedPage;
      origin: string;
      hostname: string | undefined;
    }
  | {
      kind: "not_found";
    }
  | {
      kind: "unavailable";
    };



/**
 * Reuse the published-page result for the same request
 * headers object, including error recovery rendering.
 *
 * Never key this cache by hostname or tenant identifier.
 * No persistent or cross-request content caching is intended.
 */
const requestPageLoads =
  new WeakMap<object, Promise<PageLoadResult>>();

async function loadPage(): Promise<PageLoadResult> {
  const requestHeaders = await headers();

  const existing = requestPageLoads.get(requestHeaders);

  if (existing) {
    return existing;
  }

  const pending = fetchPublishedPage(
    requestHeaders.get("host")
  );

  requestPageLoads.set(requestHeaders, pending);

  return pending;
}

async function fetchPublishedPage(
  host: string | null
): Promise<PageLoadResult> {



  if (!host) {
    return { kind: "not_found" };
  }

  const origin = getDjangoApiOrigin();
  const urlPolicy = getPublishedPageUrlPolicy();

  const url = new URL("/api/page/", origin);
  url.searchParams.set("host", host);

  const requestId = randomUUID();

  let response: Response;

  try {
    response = await fetch(url, {
      headers: { "X-Request-ID": requestId },
      cache: "no-store",
      redirect: "error",
      signal: AbortSignal.timeout(6000),
    });
  } catch {
    console.error(
      "request_id=%s django_failure=%s",
      requestId,
      "transport"
    );

    return { kind: "unavailable" };
  }

  console.info(
    "request_id=%s django_status=%s",
    requestId,
    response.status
  );

  if (response.status === 404) {
    return { kind: "not_found" };
  }

  if (!response.ok) {
    return { kind: "unavailable" };
  }

  let page: unknown;

  try {
    page = await response.json();
  } catch {
    console.error(
      "request_id=%s django_failure=%s",
      requestId,
      "response_body"
    );

    return { kind: "unavailable" };
  }

  if (!isPublishedPage(page, urlPolicy.allowLocalHttp, urlPolicy.localDomain)){
    console.error(
      "request_id=%s django_failure=%s",
      requestId,
      "response_contract"
    );

    return { kind: "unavailable" };
  }

  const hostname = url.searchParams
    .get("host")
    ?.toLowerCase()
    .split(":")[0]
    ?.replace(/\.$/, "");
  return {
    kind: "success",
    page,
    origin,
    hostname,
  };
};

export async function generateMetadata({
  params,
}: PageProps): Promise<Metadata> {
  if ((await params).slug?.length) notFound();

  const result = await loadPage();

  if (result.kind === "not_found") {
    notFound();
  }

  if (result.kind === "unavailable") {
    return {
      title: "Website temporarily unavailable",
      robots: {
        index: false,
        follow: false,
      },
      icons: { icon: DIVISHA_FAVICON },
    };
  }

  const { page, hostname } = result;

// Development environments must not emit production canonical URLs.
  const canonical =
    !isLocalServerEnvironment() &&
    hostname &&
    /^(?:[a-z0-9-]+\.)+[a-z0-9-]+$/.test(hostname) &&
    !hostname.endsWith(".localhost") &&
    !/^[\d.]+$/.test(hostname)
      ? `https://${canonicalHostname(page, hostname)}/`
      : undefined;

  const faviconUrl =
    !("page_type" in page) &&
    "favicon_url" in page &&
    typeof page.favicon_url === "string"
      ? page.favicon_url
      : null;

  return {
    title: page.title,
    description: page.description,
    alternates: { canonical },
    icons: { icon: faviconUrl || DIVISHA_FAVICON },
  };
}

function canonicalHostname(
  page: PublishedPage,
  hostname: string
) {
  return "page_type" in page &&
    page.page_type === "platform_landing" &&
    hostname === "www.divisha.org"
    ? "divisha.org"
    : hostname;
}

type PageProps = {
  params: Promise<{ slug?: string[] }>;
};

export default async function Page({ params }: PageProps) {
  if ((await params).slug?.length) notFound();

  const result = await loadPage();

  if (result.kind === "not_found") {
    notFound();
  }

  if (result.kind === "unavailable") {
    throw new Error("The website could not be loaded.");
  }

  const { page, origin } = result;

  if ("page_type" in page) {
    return (
      <main className="landing">
        <h1>{page.title}</h1>
        <p>{page.description}</p>

        {page.pricing && (
          <section aria-labelledby="pricing-heading">
            <h2 id="pricing-heading">Pricing</h2>
            <p className="pricing">{page.pricing}</p>
          </section>
        )}

        {(page.links?.length ?? 0) > 0 && (
          <nav aria-label="Business types">
            {page.links!.map(({ label, href }) => (
              <a key={href} href={href}>
                {label}
              </a>
            ))}
          </nav>
        )}
      </main>
    );
  }

  return (
    <TenantSite
      page={page}
      loginUrl={new URL("/panel/login/", origin).href}
    />
  );
}
