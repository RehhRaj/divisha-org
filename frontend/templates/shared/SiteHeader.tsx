import { MenuSearch } from "./MenuSearch";
import type { PublishedTenantSite, SiteNavigation } from "../types";
import styles from "./BasicSite.module.css";

export function SiteHeader({ section, hours, contact, navigation, siteName, offerings, whatsappUrl }: {
  section?: string;
  hours?: string;
  contact?: string;
  navigation?: SiteNavigation | null;
  siteName: string;
  offerings?: PublishedTenantSite["offerings"];
  whatsappUrl?: string | null;
}) {
  if (navigation) {
    const hasStorefrontControls = navigation.style === "quick-order" || navigation.style === "brand-store";
    const links = navigation.links.map(({ label, href }) => (
      <a key={href} href={href} aria-current={href === "#home" ? "page" : undefined}>{label}</a>
    ));
    const brandAction = navigation.style === "brand-store"
      ? navigation.links.find(({ href }) => href === "#offerings")
      : undefined;
    const showBottomLinks = navigation.style === "quick-order" && navigation.mobile_bottom_bar;

    return (
      <header className={styles.smartHeader} data-storefront={hasStorefrontControls || undefined}>
        {navigation.announcement && <p className={styles.announcement}>{navigation.announcement}</p>}
        <div className={styles.headerRow}>
          <a className={styles.brand} href="#home">
            {navigation.logo_url && <img src={navigation.logo_url} alt="" />}
            <span>{siteName}</span>
          </a>
          <nav className={styles.smartLinks} aria-label="Website navigation">{links}</nav>
          {hasStorefrontControls && (
            <div className={styles.headerActions}>
              {!!offerings?.length && <MenuSearch items={offerings} />}
              <details name="storefront-controls" className={styles.mobileMenu}>
                <summary aria-label="Open navigation" className={styles.headerControl}>
                  <span aria-hidden="true" className={styles.menuIcon} />
                </summary>
                <nav className={styles.headerPanel} aria-label="Mobile menu">{links}</nav>
              </details>
            </div>
          )}
        </div>
        {(showBottomLinks || brandAction || whatsappUrl) && (
          <nav className={styles.bottomNavigation} aria-label="Mobile shortcuts">
            {showBottomLinks && links}
            {brandAction && <a href={brandAction.href}>{brandAction.label}</a>}
            {whatsappUrl && <a href={whatsappUrl}>WhatsApp</a>}
          </nav>
        )}
      </header>
    );
  }

  return (section || hours || contact) ? (
    <nav className={styles.links} aria-label="Website navigation">
      {section && <a href="#offerings">{section}</a>}
      {hours && <a href="#hours">Opening hours</a>}
      {contact && <a href="#contact">Contact</a>}
    </nav>
  ) : null;
}
