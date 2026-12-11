import type * as PageTree from "fumadocs-core/page-tree";
import { source } from "@/lib/source";

/**
 * Sidebar trees, trimmed per page.
 *
 * fumadocs keeps every page that a meta.json does not list in `tree.fallback`. Here that is
 * ~2,000 generated reference pages (~400 KB of JSON), and the layout would serialize all of it
 * into every page. Instead each page gets the listed tree only, plus, for an unlisted page,
 * a single entry for itself inside its folder, so the sidebar opens the right section.
 */

type FooterItem = Pick<PageTree.Item, "name" | "description" | "url">;

const fullTree = source.getPageTree();

/** The tree as shown in the sidebar: listed pages only. */
export const navTree: PageTree.Root = { ...fullTree, fallback: undefined };

const FALLBACK_PREFIX = "fallback:";

function findPagePath(
  nodes: PageTree.Node[],
  url: string,
  path: PageTree.Folder[] = [],
): PageTree.Folder[] | undefined {
  for (const node of nodes) {
    if (node.type === "page" && node.url === url) return path;
    if (node.type === "folder") {
      if (node.index?.url === url) return path;
      const found = findPagePath(node.children, url, [...path, node]);
      if (found) return found;
    }
  }
  return undefined;
}

/** Copy of `nodes` with `page` appended to the folder whose id is `folderId`. */
function insertPage(nodes: PageTree.Node[], folderId: string, page: PageTree.Item): PageTree.Node[] | undefined {
  for (let i = 0; i < nodes.length; i++) {
    const node = nodes[i];
    if (node.type !== "folder") continue;
    const children =
      node.$id === folderId ? [...node.children, page] : insertPage(node.children, folderId, page);
    if (children) {
      const copy = [...nodes];
      copy[i] = { ...node, children, defaultOpen: true };
      return copy;
    }
  }
  return undefined;
}

function pageNode(url: string): PageTree.Item | undefined {
  const fallbackPath = fullTree.fallback && findPagePath(fullTree.fallback.children, url);
  const folder = fallbackPath?.at(-1);
  return folder?.children.find((n): n is PageTree.Item => n.type === "page" && n.url === url);
}

/** Sidebar tree for the page at `url`. */
export function getPageTree(url: string): PageTree.Root {
  if (findPagePath(navTree.children, url)) return navTree;

  const fallbackPath = fullTree.fallback && findPagePath(fullTree.fallback.children, url);
  const page = pageNode(url);
  if (!fallbackPath || !page) return navTree;

  // Attach the page to the deepest listed folder that matches its fallback folders.
  for (const folder of [...fallbackPath].reverse()) {
    const id = folder.$id?.startsWith(FALLBACK_PREFIX) ? folder.$id.slice(FALLBACK_PREFIX.length) : folder.$id;
    if (!id) continue;
    const children = insertPage(navTree.children, id, page);
    if (children) return { ...navTree, $id: `${navTree.$id}:${url}`, children };
  }
  return navTree;
}

/**
 * Previous/next links for an unlisted page: its neighbours in its fallback folder
 * (e.g. the other elements of the same standard). Undefined for listed pages, whose
 * footer is worked out from the sidebar tree.
 */
export function getFallbackFooterItems(url: string): { previous?: FooterItem; next?: FooterItem } | undefined {
  if (findPagePath(navTree.children, url)) return undefined;
  const folder = fullTree.fallback && findPagePath(fullTree.fallback.children, url)?.at(-1);
  if (!folder) return undefined;

  const pages = folder.children.filter((n): n is PageTree.Item => n.type === "page" && !n.external);
  const index = pages.findIndex((p) => p.url === url);
  if (index === -1) return undefined;

  const pick = (p?: PageTree.Item): FooterItem | undefined =>
    p && { name: p.name, description: p.description, url: p.url };
  return { previous: pick(pages[index - 1]), next: pick(pages[index + 1]) };
}
