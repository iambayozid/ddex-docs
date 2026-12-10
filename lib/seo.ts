import { docsCollections } from "@/lib/docs-collections";
import { siteConfig } from "@/lib/site-config";
import { source } from "@/lib/source";
import type * as PageTree from "fumadocs-core/page-tree";

type Page = (typeof source)["$inferPage"];

/** Absolute URL for a site path. */
export function absoluteUrl(path = "/"): string {
  return `${siteConfig.url}${path.startsWith("/") ? path : `/${path}`}`;
}

/** Path of the generated Open Graph image for a page. */
export function getOgImagePath(slugs: readonly string[]): string {
  return ["/og/docs", ...slugs, "image.png"].join("/");
}

/** The top-level section (Guide, ERN, ...) a page belongs to. */
export function getSection(slugs: readonly string[]) {
  return docsCollections.find((collection) => collection.id === slugs[0]);
}

let referenceGroups: Map<string, string> | undefined;

/** Name of each reference group by its URL segment, e.g. "ern-432" -> "ERN 4.3.2". */
function getReferenceGroups(): Map<string, string> {
  if (referenceGroups) return referenceGroups;
  referenceGroups = new Map();

  const firstUrl = (node: PageTree.Node): string | undefined => {
    if (node.type === "page") return node.url;
    if (node.type === "folder") {
      if (node.index) return node.index.url;
      for (const child of node.children) {
        const url = firstUrl(child);
        if (url) return url;
      }
    }
  };

  const reference = source
    .getPageTree()
    .children.find((node) => node.type === "folder" && firstUrl(node)?.startsWith("/reference/"));

  if (reference?.type === "folder") {
    for (const node of reference.children) {
      if (node.type !== "folder" || typeof node.name !== "string") continue;
      const segment = firstUrl(node)?.split("/")[2];
      if (segment) referenceGroups.set(segment, node.name);
    }
  }
  return referenceGroups;
}

/**
 * Title and description for search results.
 * Reference pages share names across standards (e.g. "PartyName" exists in ERN, MEAD and RIN),
 * so the standard is added to keep every title and description unique.
 */
export function getSeoText(page: Page): { title: string; description: string } {
  const { title } = page.data;
  const description = page.data.description ?? "";

  if (page.slugs[0] === "reference" && page.slugs.length > 2) {
    const group = getReferenceGroups().get(page.slugs[1]);
    if (group) {
      return {
        title: `${title} · ${group}`,
        description: `${title} (${group}): ${description}`,
      };
    }
  }

  return { title, description: description || siteConfig.description };
}

/** Structured data (schema.org) for a docs page: the article and its breadcrumb trail. */
export function getPageJsonLd(page: Page) {
  const url = absoluteUrl(page.url);
  const section = getSection(page.slugs);
  const publisher = {
    "@type": "Organization",
    name: siteConfig.credit.name,
    url: siteConfig.credit.href,
  };

  const breadcrumbs = [
    { name: siteConfig.name, url: absoluteUrl("/") },
    ...(section ? [{ name: section.title, url: absoluteUrl(section.defaultPath) }] : []),
    { name: page.data.title, url },
  ];

  return [
    {
      "@context": "https://schema.org",
      "@type": "TechArticle",
      headline: page.data.title,
      description: page.data.description,
      url,
      mainEntityOfPage: url,
      image: absoluteUrl(getOgImagePath(page.slugs)),
      inLanguage: "en",
      articleSection: section?.title,
      isPartOf: { "@type": "WebSite", name: siteConfig.name, url: absoluteUrl("/") },
      author: publisher,
      publisher,
    },
    {
      "@context": "https://schema.org",
      "@type": "BreadcrumbList",
      itemListElement: breadcrumbs.map((crumb, index) => ({
        "@type": "ListItem",
        position: index + 1,
        name: crumb.name,
        item: crumb.url,
      })),
    },
  ];
}

/** Serialise JSON-LD safely for a <script> tag. */
export function jsonLdScript(data: unknown): string {
  return JSON.stringify(data).replace(/</g, "\\u003c");
}
