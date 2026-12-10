import { readFileSync } from "node:fs";
import { join } from "node:path";
import { ImageResponse } from "next/og";
import { notFound } from "next/navigation";
import { source } from "@/lib/source";
import { getSection, getSeoText } from "@/lib/seo";
import { siteConfig } from "@/lib/site-config";

/**
 * Open Graph / Twitter card image for every docs page: /og/docs/<page path>/image.png
 * Hand-written pages are rendered at build time; generated reference pages are
 * rendered on first request and then cached.
 */

export const revalidate = false;

const WIDTH = 1200;
const HEIGHT = 630;

const fonts = [
  {
    name: "Geist",
    data: readFileSync(join(process.cwd(), "assets/fonts/Geist-Medium.ttf")),
    weight: 500 as const,
    style: "normal" as const,
  },
  {
    name: "Geist",
    data: readFileSync(join(process.cwd(), "assets/fonts/Geist-SemiBold.ttf")),
    weight: 600 as const,
    style: "normal" as const,
  },
];
const logo = `data:image/png;base64,${readFileSync(
  join(process.cwd(), "public/brand/dev-burg-logo-light.png"),
).toString("base64")}`;

export function generateStaticParams() {
  return source
    .getPages()
    .filter((page) => page.slugs[0] !== "reference")
    .map((page) => ({ slug: [...page.slugs, "image.png"] }));
}

export async function GET(
  _request: Request,
  { params }: { params: Promise<{ slug: string[] }> },
) {
  const { slug } = await params;
  if (slug.at(-1) !== "image.png") notFound();

  const page = source.getPage(slug.slice(0, -1));
  if (!page) notFound();

  const { title } = getSeoText(page);
  const description = page.data.description ?? "";
  const section = getSection(page.slugs)?.title ?? siteConfig.name;

  return new ImageResponse(
    <div
      style={{
        width: "100%",
        height: "100%",
        display: "flex",
        flexDirection: "column",
        padding: 72,
        color: "#fafafa",
        backgroundColor: "#0a0a0a",
        backgroundImage:
          "radial-gradient(circle at 100% 0%, rgba(255,255,255,0.10), rgba(255,255,255,0) 55%)",
        fontFamily: "Geist",
      }}
    >
      <div style={{ display: "flex", alignItems: "center", fontSize: 30, fontWeight: 600 }}>
        {siteConfig.name}
        <span style={{ marginLeft: 16, color: "#737373", fontWeight: 500 }}>/ {section}</span>
      </div>

      <div style={{ display: "flex", flexDirection: "column", marginTop: "auto" }}>
        <div
          style={{
            display: "flex",
            fontSize: title.length > 48 ? 60 : 76,
            fontWeight: 600,
            lineHeight: 1.08,
            letterSpacing: "-0.035em",
            maxWidth: 1056,
          }}
        >
          {title}
        </div>
        {description && (
          <div
            style={{
              display: "flex",
              marginTop: 24,
              fontSize: 30,
              lineHeight: 1.35,
              color: "#a3a3a3",
              maxWidth: 1000,
            }}
          >
            {description.length > 150 ? `${description.slice(0, 147).trimEnd()}…` : description}
          </div>
        )}
      </div>

      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          marginTop: 56,
          paddingTop: 28,
          borderTop: "1px solid #262626",
          fontSize: 24,
          color: "#a3a3a3",
        }}
      >
        <div style={{ display: "flex", alignItems: "center" }}>
          <span style={{ marginRight: 16 }}>Developed by</span>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={logo} alt="" width={155} height={35} />
        </div>
        <span>{new URL(siteConfig.url).host}</span>
      </div>
    </div>,
    { width: WIDTH, height: HEIGHT, fonts },
  );
}
