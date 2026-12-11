import type { ReactNode } from "react";
import type * as PageTree from "fumadocs-core/page-tree";
import { DocsLayout } from "fumadocs-ui/layouts/notebook";
import { DocsSiteHeader } from "@/components/docs-site-header";
import { baseOptions } from "@/lib/layout.shared";
import { navTree } from "@/lib/page-tree";

/** Header + sidebar around every docs page. `tree` defaults to the listed pages only. */
export function DocsShell({ tree = navTree, children }: { tree?: PageTree.Root; children: ReactNode }) {
  return (
    <DocsLayout
      {...baseOptions()}
      tree={tree}
      nav={{ mode: "top" }}
      tabs={false}
      slots={{ header: DocsSiteHeader }}
      sidebar={{
        collapsible: true,
        defaultOpenLevel: 1,
      }}
    >
      {children}
    </DocsLayout>
  );
}
