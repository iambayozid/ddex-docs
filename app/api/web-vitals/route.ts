/**
 * Receives Core Web Vitals beacons from components/web-vitals.tsx.
 * They are logged as one JSON line each, so any log drain (Vercel, Datadog, Axiom, ...)
 * can chart them. Forward them to an analytics store here if you add one.
 */

const METRICS = new Set(["LCP", "CLS", "INP", "FCP", "TTFB"]);
const RATINGS = new Set(["good", "needs-improvement", "poor"]);

/** A real beacon is ~250 bytes; anything much larger is not from components/web-vitals.tsx. */
const MAX_BODY_BYTES = 2048;

export async function POST(request: Request) {
  const declaredLength = Number(request.headers.get("content-length") ?? 0);
  if (declaredLength > MAX_BODY_BYTES) {
    return new Response(null, { status: 413 });
  }

  let metric: Record<string, unknown>;
  try {
    const text = await request.text();
    if (text.length > MAX_BODY_BYTES) return new Response(null, { status: 413 });
    metric = JSON.parse(text);
  } catch {
    return new Response(null, { status: 400 });
  }
  if (!metric || typeof metric !== "object") {
    return new Response(null, { status: 400 });
  }

  const { name, value, rating, page } = metric;
  if (
    typeof name !== "string" ||
    !METRICS.has(name) ||
    typeof value !== "number" ||
    !Number.isFinite(value)
  ) {
    return new Response(null, { status: 400 });
  }

  console.info(
    JSON.stringify({
      type: "web-vitals",
      name,
      value: Math.round(value * 1000) / 1000,
      rating: typeof rating === "string" && RATINGS.has(rating) ? rating : undefined,
      page: typeof page === "string" ? page.slice(0, 300) : undefined,
    }),
  );

  return new Response(null, { status: 204 });
}
