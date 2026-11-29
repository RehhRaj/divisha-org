"use client";

import { useState } from "react";
import type { PublishedTenantSite } from "../types";
import styles from "./BasicSite.module.css";

export function MenuSearch({ items }: {
  items: NonNullable<PublishedTenantSite["offerings"]>;
}) {
  const [query, setQuery] = useState("");
  const term = query.trim().toLowerCase();
  const results = term
    ? items.filter(({ name, detail }) =>
      name.toLowerCase().includes(term) || detail.toLowerCase().includes(term))
    : [];

  return (
    <details name="storefront-controls" className={styles.headerDisclosure}>
      <summary aria-label="Search offerings" className={styles.headerControl}>
        <span aria-hidden="true" className={styles.searchIcon} />
      </summary>
      <div className={styles.headerPanel}>
        <label>
          Search offerings
          <input type="search" value={query} onChange={(event) => setQuery(event.target.value)} />
        </label>
        {term && (
          <>
            <p role="status">{results.length ? `${results.length} found` : "No matching items."}</p>
            {!!results.length && (
              <ul>
                {results.map(({ name, detail }, index) => (
                  <li key={index}><strong>{name}</strong>{detail && <div>{detail}</div>}</li>
                ))}
              </ul>
            )}
          </>
        )}
      </div>
    </details>
  );
}
