# DDEX Docs (unofficial)

A developer-friendly guide to the DDEX music-industry standards: ERN, MEAD, PIE, RIN, DSR, CDM, MWN, MWL, LoD, BWARM, LRAW, RDR, ECM, AR, Catalogue Transfer and Web3/NFT.

This site is **not affiliated with or endorsed by DDEX**. The official specifications at [ddex.net](https://ddex.net) and [kb.ddex.net](https://kb.ddex.net) are the authoritative source. Implementing a DDEX standard requires a (free) DDEX implementation licence.

Developed by [Dev Burg](https://devburg.co).

## Quick start

Requires [bun](https://bun.sh) and, for the generators only, Python 3.

```bash
bun install
bun run dev      # http://localhost:3000
```

| Command | What it does |
| --- | --- |
| `bun run dev` | Development server |
| `bun run build` | Production build |
| `bun run start` | Serve the production build |
| `bun run lint` | ESLint |
| `bun run generate:reference` | Rebuild `content/docs/reference/` from `data/schemas/*.json` |
| `bun run generate:dsr` | Rebuild `content/docs/standards/dsr/records.mdx` from `data/dsr/records.json` |

## Environment

Copy `.env.example` to `.env.local` (or set these in your host):

| Variable | Purpose |
| --- | --- |
| `NEXT_PUBLIC_SITE_URL` | Production URL, no trailing slash. Used for canonical links, Open Graph, `sitemap.xml` and `robots.txt`. |
| `GOOGLE_SITE_VERIFICATION` | Optional Google Search Console token. |

## SEO and monitoring

- **Metadata:** every page gets a title, description, canonical URL, Open Graph and Twitter tags, plus schema.org `TechArticle` and `BreadcrumbList` data. Reference pages add the standard to the title (e.g. "Brand · ERN 4.3.2") so titles stay unique.
- **Social images:** `/og/docs/<page>/image.png` (`app/og/docs/[...slug]/route.tsx`). Hand-written pages are rendered at build time; reference pages on first request, then cached.
- **Crawling:** `sitemap.xml` lists all pages; `robots.txt` allows everything except `/api/`.
- **Icons:** `app/favicon.ico`, `app/icon.png`, `app/apple-icon.png`, `app/manifest.ts`.
- **Web vitals:** LCP, CLS, INP, FCP and TTFB are sent from the browser (production only) to `/api/web-vitals`, which logs one JSON line per metric. Point a log drain at it or forward them to your analytics in `app/api/web-vitals/route.ts`.
- **Security headers:** set in `next.config.ts` (HSTS, nosniff, frame options, referrer and permissions policy).

## Project structure

```text
app/                   Next.js routes: docs pages, OG images, sitemap, robots, search and web-vitals APIs
assets/fonts/          Geist fonts for OG images (SIL Open Font License)
components/            Site UI: header, page footer and credit, sponsor box, code blocks
content/docs/
  guide/               Plain-language concepts (data model, identifiers, dates, territories, ...)
  ern/                 Hand-written ERN 4.3.2 guide
  standards/           One page per other DDEX standard (+ generated DSR record tables)
  reference/           GENERATED element and value reference. Do not edit by hand
data/
  schemas/             Official XSDs converted to JSON (input for the reference generator)
  dsr/records.json     DSR record definitions (input for the DSR generator)
lib/
  site-config.ts       Site name, description, URL, keywords, nav, credit and sponsors
  seo.ts               Page titles, OG image paths and structured data
  docs-collections.ts  Top-level sections shown in the header
public/brand/          Dev Burg logos
scripts/               Python generators and converters
```

Sidebar order inside each folder is set by its `meta.json`.

## Common edits

- **Write or fix a guide page:** edit the `.mdx` file under `content/docs/`. A new page must also be listed in its folder's `meta.json`.
- **Add a sponsor:** add an entry to `sponsors` in `lib/site-config.ts` and put its logo in `public/brand/`. The "Sponsored" box shows on every page and disappears when the list is empty.
- **Change the credit:** edit `credit` in `lib/site-config.ts`.
- **Change the reference pages:** change the data in `data/` or the generator in `scripts/`, then run the matching `generate:*` command. Never edit generated pages directly.

## Data sources

- `data/schemas/*.json` was produced by `scripts/xsd_to_json.py` from the official XSDs (ERN 4.3.2 and 3.8.3, ERN-C, MEAD, PIE, RIN, MWN, MWL, MWL-US, LoD, RDR-N, RDR-C, MLC, LRAW, CT, DPID, plus the allowed-value sets). The XSDs themselves are not stored in this repo.
- `data/dsr/records.json` was produced by `scripts/dsr_records_to_json.py` from the DSR Part 8 record definitions (42 records). Six records named in the profiles (`DE01`, `ML01`, `RC01`, `SR03`, `SU05`, `SY10`) were not in the source pages.
- Definitions in the generated reference are quoted from DDEX's schemas and specifications. The guide pages are original explanations.

## Before publishing

- Set `NEXT_PUBLIC_SITE_URL` to the real domain (the fallback is the placeholder `ddex-docs.vercel.app`).
- After launch, submit `https://<domain>/sitemap.xml` in Google Search Console and Bing Webmaster Tools.
- Check the DDEX licence terms for redistributing schema definitions.

## License

The site code is based on the [hexui-sh docs-template](https://github.com/hexui-sh/docs-template) (Fumadocs), MIT licensed; see `LICENSE.md`. DDEX standards and definitions © DDEX, used under its terms.
