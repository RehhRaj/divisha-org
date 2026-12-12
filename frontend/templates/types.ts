
/**
 * Published tenant website contract.
 *
 * This interface represents the data accepted by the
 * published-page runtime validator in lib/page-contract.ts.
 *
 * Required properties may still contain empty content
 * or null where the runtime contract permits it.
 *
 * Keep this interface, the runtime validator and the
 * Django published-page API schema coordinated when
 * introducing or modifying fields.
 */
export interface PublishedTenantSite {
  design: string;
  story_image_url: string | null;
  title: string;
  site_name: string;
  favicon_url: string | null;
  hero_image_url: string | null;
  whatsapp_url: string | null;
  description: string;
  template: string;
  business_type: string;
  presentation: {
    layout: string;
    palette: string;
  } | null;
  offerings: {
    name: string;
    detail: string;
    image_url: string | null;
  }[];
  hours: string;
  contact: string;
  navigation: SiteNavigation | null;
}

export interface TenantSiteProps {
  page: PublishedTenantSite;
  loginUrl: string;
}

export interface SiteNavigation {
  style: string;
  logo_url: string | null;
  announcement: string;
  links: {
    label: string;
    href: string;
  }[];
  mobile_bottom_bar: boolean;
}
