import type { Metadata } from "next";
import { NotFoundContent } from "@/components/not-found-content";

export const metadata: Metadata = {
  title: "Page not found",
  robots: { index: false, follow: true },
};

/** 404 inside the docs layout, so the header and sidebar stay visible. */
export default function NotFound() {
  return <NotFoundContent />;
}
