import type { ComponentType, SVGProps } from "react";
import { BookOpen, Braces, FileArchive, Library, Send } from "lucide-react";

type CollectionIcon = ComponentType<SVGProps<SVGSVGElement>>;

export interface DocsCollection {
  id: string;
  title: string;
  path: `/${string}`;
  defaultPath: `/${string}`;
  description: string;
  icon: CollectionIcon;
}

export const docsCollections = [
  {
    id: "guide",
    title: "Guide",
    path: "/guide",
    defaultPath: "/guide/introduction",
    description: "What DDEX is, core concepts, identifiers and how to implement it.",
    icon: BookOpen,
  },
  {
    id: "ern",
    title: "ERN (Release Delivery)",
    path: "/ern",
    defaultPath: "/ern/overview",
    description: "Build NewReleaseMessages: every section, profile, deal and life-cycle rule.",
    icon: Send,
  },
  {
    id: "standards",
    title: "Other Standards",
    path: "/standards",
    defaultPath: "/standards/overview",
    description: "MEAD, PIE, RIN, DSR, CDM, MWN, MWL, RDR, BWARM and the rest.",
    icon: Library,
  },
  {
    id: "samples",
    title: "Samples",
    path: "/samples",
    defaultPath: "/samples/overview",
    description: "Sample DDEX files to download for every standard and version, checked against the XSDs.",
    icon: FileArchive,
  },
  {
    id: "reference",
    title: "Reference",
    path: "/reference",
    defaultPath: "/reference/overview",
    description: "Every element, composite and allowed value, generated from the official XSDs.",
    icon: Braces,
  },
] as const satisfies readonly DocsCollection[];

export type DocsCollectionId = (typeof docsCollections)[number]["id"];

function matchesPath(pathname: string, path: string): boolean {
  return pathname === path || pathname.startsWith(`${path}/`);
}

export function getDocsCollection(
  pathname: string,
): (typeof docsCollections)[number] | undefined {
  return docsCollections.find((collection) =>
    matchesPath(pathname, collection.path),
  );
}

export function getDocsPath(slug?: readonly string[]): string {
  return slug?.length ? `/${slug.join("/")}` : "/";
}

const legacyPrefixes: readonly (readonly [string, string])[] = [];

const legacyPages = new Map<string, string>([]);

export function getDocsRedirect(slug?: readonly string[]): string | undefined {
  const pathname = getDocsPath(slug);

  if (pathname === "/") {
    return docsCollections[0].defaultPath;
  }

  const collection = docsCollections.find(
    (candidate) => candidate.path === pathname,
  );
  if (collection) {
    return collection.defaultPath;
  }

  const exactRedirect = legacyPages.get(pathname);
  if (exactRedirect) {
    return exactRedirect;
  }

  for (const [from, to] of legacyPrefixes) {
    if (matchesPath(pathname, from)) {
      return pathname.replace(from, to);
    }
  }
}
