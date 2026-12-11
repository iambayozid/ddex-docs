import type { Metadata } from "next";
import { notFound, redirect } from "next/navigation";
import {
  DocsDescription,
  DocsPage,
  DocsTitle,
} from "fumadocs-ui/layouts/notebook/page";
import { getPageMarkdownUrl, source } from "@/lib/source";
import { getMDXComponents } from "@/mdx-components";
import { docsCollections, getDocsRedirect } from "@/lib/docs-collections";
import { DocsPageActions } from "@/components/docs-page-actions";
import { Footer } from "@/components/docs-footer";
import { Sponsors } from "@/components/sponsors";
import { siteConfig } from "@/lib/site-config";
import { getFallbackFooterItems } from "@/lib/page-tree";
import {
  getOgImagePath,
  getPageJsonLd,
  getSeoText,
  jsonLdScript,
} from "@/lib/seo";

export default async function Page({
  params,
}: {
  params: Promise<{ slug?: string[] }>;
}) {
  const { slug } = await params;
  const redirectPath = getDocsRedirect(slug);
  if (redirectPath) redirect(redirectPath);

  const page = source.getPage(slug);
  if (!page) notFound();

  const MDX = page.data.body;
  const markdownUrl = getPageMarkdownUrl(page).url;

  return (
    <DocsPage
      toc={page.data.toc}
      className="p-4 md:p-4 xl:p-4 mt-2"
      tableOfContent={{
        container: { className: "p-4" },
        footer: <Sponsors className="mt-4" />,
      }}
      tableOfContentPopover={{ enabled: false }}
      slots={{ footer: Footer }}
      footer={{ items: getFallbackFooterItems(page.url) }}
    >
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: jsonLdScript(getPageJsonLd(page)) }}
      />
      <div className="flex w-full flex-row items-start justify-between gap-2">
        <div className="flex flex-col gap-2">
          <DocsTitle>{page.data.title}</DocsTitle>
          <DocsDescription className="text-base">
            {page.data.description}
          </DocsDescription>
        </div>
        <div className="hidden xl:block mt-2">
          <DocsPageActions markdownUrl={markdownUrl} />
        </div>
      </div>
      <div className="typeset typeset-docs mdx-content flex-1">
        <MDX components={getMDXComponents()} />
      </div>
      <Sponsors className="mt-8 xl:hidden" />
    </DocsPage>
  );
}

/** Only prebuilt paths exist; any other URL gets the static 404 instead of an on-demand render. */
export const dynamicParams = false;

export function generateStaticParams() {
  return [
    ...source.generateParams(),
    // Redirect-only paths: "/" and each section root (handled by getDocsRedirect)
    { slug: [] },
    ...docsCollections.map((collection) => ({ slug: [collection.id] })),
  ];
}

export async function generateMetadata({
  params,
}: {
  params: Promise<{ slug?: string[] }>;
}): Promise<Metadata> {
  const { slug } = await params;
  const redirectPath = getDocsRedirect(slug);
  if (redirectPath) redirect(redirectPath);

  const page = source.getPage(slug);
  if (!page) notFound();

  const { title, description } = getSeoText(page);
  const image = {
    url: getOgImagePath(page.slugs),
    width: 1200,
    height: 630,
    alt: title,
  };

  return {
    title,
    description,
    alternates: {
      canonical: page.url,
      types: { "text/markdown": getPageMarkdownUrl(page).url },
    },
    openGraph: {
      type: "article",
      siteName: siteConfig.name,
      locale: "en_US",
      url: page.url,
      title,
      description,
      images: [image],
    },
    twitter: {
      card: "summary_large_image",
      title,
      description,
      images: [image],
    },
  };
}
