import { docsCollections } from "@/lib/docs-collections";

/**
 * Central site configuration.
 *
 * This is the single source of truth for branding and navigation.
 * Update the values below to re-brand the entire template without
 * touching any component.
 */

export interface NavLink {
  title: string;
  href: string;
  /** Mark the link as external (opens in a new tab). */
  external?: boolean;
}

export interface Sponsor {
  name: string;
  href: string;
  /** Logo for light mode. */
  logo: string;
  /** Logo for dark mode (falls back to `logo`). */
  logoDark?: string;
  /** Short headline. */
  title: string;
  /** One or two sentences. */
  description: string;
  /** Call-to-action label. */
  cta: string;
}

export const siteConfig = {
  /** Project name shown in the header and metadata. */
  name: "DDEX Docs",
  /** Short description used for SEO metadata. */
  description:
    "An unofficial, developer-first guide to the DDEX music-industry standards: ERN, MEAD, PIE, DSR, CDM, MWN, RDR and more, with plain-language explanations and a complete element reference.",
  /** Tagline shown on the home page hero. */
  tagline: "DDEX explained for developers",
  /**
   * Production URL, used for canonical links, Open Graph, the sitemap and robots.txt.
   * Set NEXT_PUBLIC_SITE_URL in the hosting environment (no trailing slash).
   */
  url: (process.env.NEXT_PUBLIC_SITE_URL ?? "https://ddex-docs.vercel.app").replace(/\/$/, ""),
  /** Search keywords for the whole site. */
  keywords: [
    "DDEX",
    "ERN",
    "Electronic Release Notification",
    "DDEX ERN 4.3",
    "NewReleaseMessage",
    "MEAD",
    "DSR",
    "music metadata",
    "music distribution",
    "DSP delivery",
    "ISRC",
    "UPC",
    "DDEX XML",
  ],

  /** Credit shown at the bottom of every page. */
  credit: {
    name: "Dev Burg",
    href: "https://devburg.co",
    /** Dark logo for light mode, light logo for dark mode (496×112). */
    logo: "/brand/dev-burg-logo.png",
    logoDark: "/brand/dev-burg-logo-light.png",
  },

  /**
   * Sponsors shown in the "Sponsored" box on every page
   * (under "On this page" on wide screens, at the bottom of the page otherwise).
   * Add, remove or reorder entries here.
   */
  sponsors: [
    {
      name: "Dev Burg",
      href: "https://devburg.co",
      logo: "/brand/dev-burg-logo.png",
      logoDark: "/brand/dev-burg-logo-light.png",
      title: "Own your DDEX delivery and music distribution stack",
      description:
        "Stop renting your pipeline. Dev Burg builds custom DDEX delivery systems and distribution infrastructure that send your catalog straight to DSPs, under your control.",
      cta: "Build it with Dev Burg",
    },
  ] satisfies Sponsor[],

  nav: [
    ...docsCollections.map((collection) => ({
      title: collection.title,
      href: collection.defaultPath,
    })),
    {
      title: "Official DDEX Knowledge Base",
      href: "https://kb.ddex.net/",
      external: true,
    },
  ] as NavLink[],

} as const;

export type SiteConfig = typeof siteConfig;
