import type { SiteNavigation } from "../types";
import styles from "./BasicSite.module.css";

export function SiteHeader({ section, hours, contact, navigation, title }: {
  section?: string;
  hours?: string;
  contact?: string;
  navigation?: SiteNavigation | null;
  title: string;
}) {
  if (navigation) {
    const links = navigation.links.map(({ label, href }) => (
      <a key={href} href={href} aria-current={href === "#home" ? "page" : undefined}>{label}</a>
    ));

    return (
      <header className={styles.smartHeader}>
        {navigation.announcement && <p className={styles.announcement}>{navigation.announcement}</p>}
        <div className={styles.headerRow}>
          <a className={styles.brand} href="#home">
            {navigation.logo_url ? <img src={navigation.logo_url} alt={title} /> : title}
          </a>
          <nav className={navigation.mobile_bottom_bar ? styles.bottomNavigation : styles.smartLinks}
            aria-label="Website navigation">
            {links}
          </nav>
        </div>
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
