"use client";

import { useReportWebVitals } from "next/web-vitals";

type Metric = Parameters<Parameters<typeof useReportWebVitals>[0]>[0];

/**
 * Sends Core Web Vitals (LCP, CLS, INP, FCP, TTFB) to /api/web-vitals.
 * Production only. The callback is module-level so it is never re-registered.
 */
function report(metric: Metric) {
  if (process.env.NODE_ENV !== "production") return;

  const body = JSON.stringify({
    name: metric.name,
    value: metric.value,
    rating: metric.rating,
    id: metric.id,
    navigationType: metric.navigationType,
    page: window.location.pathname,
  });

  if (!navigator.sendBeacon?.("/api/web-vitals", new Blob([body], { type: "application/json" }))) {
    void fetch("/api/web-vitals", { method: "POST", body, keepalive: true }).catch(() => {});
  }
}

export function WebVitals() {
  useReportWebVitals(report);
  return null;
}
