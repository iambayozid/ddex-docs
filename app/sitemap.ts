import type { MetadataRoute } from "next";
import { source } from "@/lib/source";
import { absoluteUrl } from "@/lib/seo";

/** Every docs page. Hand-written guides are weighted above the generated reference. */
export default function sitemap(): MetadataRoute.Sitemap {
  return source.getPages().map((page) => {
    const generated = page.slugs[0] === "reference" && page.slugs.length > 2;

    return {
      url: absoluteUrl(page.url),
      changeFrequency: generated ? "yearly" : "monthly",
      priority: generated ? 0.4 : page.slugs.length <= 2 ? 0.9 : 0.7,
    };
  });
}
