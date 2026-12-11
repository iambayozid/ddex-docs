import type { Metadata } from "next";
import { DocsShell } from "@/components/docs-shell";
import { NotFoundContent } from "@/components/not-found-content";

export const metadata: Metadata = {
  title: "Page not found",
  robots: { index: false, follow: true },
};

/** 404 for URLs outside the docs routes. Docs URLs use app/[[...slug]]/not-found.tsx. */
export default function NotFound() {
  return (
    <DocsShell>
      <NotFoundContent />
    </DocsShell>
  );
}
