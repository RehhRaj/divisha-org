import type { ReactNode } from "react";
import type { TenantSiteProps } from "../types";
import { SiteHeader } from "./SiteHeader";
import { SiteFooter } from "./SiteFooter";
import styles from "./BasicSite.module.css";

const layouts = {
  classic: styles.classic,
  split: styles.split,
  editorial: styles.editorial,
  card: styles.card,
  banner: styles.banner,
};

export function BasicSite({ page, loginUrl, section }: TenantSiteProps & {
  section?: { title: string; content: ReactNode };
}) {
  const layout = page.presentation?.layout ?? "classic";
  const palette = page.presentation?.palette ??
    (page.template === "education-classic" ? "forest" : "terracotta");
  const layoutClass = Object.hasOwn(layouts, layout)
    ? layouts[layout as keyof typeof layouts]
    : layouts.classic;

  const storefrontStyle = page.navigation?.style;
  const hasStorefront = !!page.design || storefrontStyle === "quick-order" || storefrontStyle === "brand-store";
  const offeringLink = page.navigation?.links.find(({ href }) => href === "#offerings");
  const showBottomNavigation = page.navigation && (
    page.navigation.mobile_bottom_bar || page.whatsapp_url || (storefrontStyle === "brand-store" && offeringLink)
  );

  return (
    <main className={`${styles.site} ${layoutClass}`} data-palette={palette} data-design={page.design || undefined} id="home"
      data-storefront={hasStorefront || undefined}
      data-bottom-navigation={!!showBottomNavigation || undefined}>
      <SiteHeader section={section?.title} hours={page.hours} contact={page.contact}
        navigation={page.navigation} siteName={page.site_name?.trim() || page.title}
        offerings={page.offerings} whatsappUrl={page.whatsapp_url} />
      <article className={styles.content}>
        <header className={hasStorefront || page.hero_image_url ? styles.storefrontHero : undefined} data-style={storefrontStyle}>
          {page.hero_image_url && <img className={styles.heroImage} src={page.hero_image_url} alt="" />}
          <div className={hasStorefront || page.hero_image_url ? styles.heroCopy : undefined}>
            <h1>{page.title}</h1>
            {((offeringLink && hasStorefront) || page.whatsapp_url) && (
              <div className={styles.heroActions}>
                {offeringLink && hasStorefront && (
                  <a href={offeringLink.href}>{storefrontStyle === "quick-order" ? `Browse ${offeringLink.label.toLowerCase()}` : offeringLink.label}</a>
                )}
                {page.whatsapp_url && <a href={page.whatsapp_url}>WhatsApp enquiry</a>}
              </div>
            )}
          </div>
        </header>
        <div id="about" className={styles.details}><p>{page.description}</p>{page.story_image_url && <img className={styles.storyImage} src={page.story_image_url} alt="" />}</div>
      </article>
      {section && (
        <section id="offerings" className={styles.section}>
          <h2>{section.title}</h2>
          {page.design ? <div className={styles.cards}>{page.offerings?.map((item, i) => <article className={styles.featureCard} key={i}>{item.image_url && <img src={item.image_url} alt="" loading="lazy" />}<div><h3>{item.name}</h3><p>{item.detail}</p>{page.whatsapp_url && <a href={page.whatsapp_url}>Enquire</a>}</div></article>)}</div> : section.content}
        </section>
      )}
      {page.hours && (
        <section id="hours" className={styles.section}>
          <h2>Opening hours</h2>
          <p>{page.hours}</p>
        </section>
      )}
      {page.contact && (
        <section id="contact" className={styles.section}>
          <h2>Contact</h2>
          <p>
            {page.contact.split(/\r?\n/).map((text, index) => {
              const line = text.trim();
              const phone = line.replace(/[ ().-]/g, "");
              const href = /^\+?\d{7,15}$/.test(phone) ? `tel:${phone}`
                : /^[a-z0-9._+-]+@[a-z0-9.-]+\.[a-z]{2,}$/i.test(line) ? `mailto:${line}`
                : undefined;
              return <span key={index}>{index > 0 && <br />}{href ? <a href={href}>{line}</a> : line}</span>;
            })}
          </p>
        </section>
      )}
      <SiteFooter loginUrl={loginUrl} />
    </main>
  );
}
