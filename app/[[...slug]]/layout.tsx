import type { ReactNode } from "react";
import { DocsShell } from "@/components/docs-shell";
import { getDocsPath } from "@/lib/docs-collections";
import { getPageTree } from "@/lib/page-tree";

export default async function DocsSegmentLayout({
  children,
  params,
}: {
  children: ReactNode;
  params: Promise<{ slug?: string[] }>;
}) {
  const { slug } = await params;
  return <DocsShell tree={getPageTree(getDocsPath(slug))}>{children}</DocsShell>;
}
