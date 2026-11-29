export interface PublishedTenantSite {
  title: string;
  site_name?: string;
  hero_image_url?: string | null;
  whatsapp_url?: string | null;
  description: string;
  template: string;
  business_type: string;
  presentation?: { layout: string; palette: string } | null;
  offerings?: { name: string; detail: string }[];
  hours?: string;
  contact?: string;
  navigation?: SiteNavigation | null;
}

export interface TenantSiteProps {
  page: PublishedTenantSite;
  loginUrl: string;
}

export interface SiteNavigation {
  style: string;
  logo_url: string | null;
  announcement: string;
  links: { label: string; href: string }[];
  mobile_bottom_bar: boolean;
}
