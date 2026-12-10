"use client";

export default function GlobalError({ reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <html lang="en">
      <body
        style={{
          minHeight: "100vh",
          margin: 0,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: 16,
          fontFamily: "system-ui, sans-serif",
          textAlign: "center",
          padding: 24,
        }}
      >
        <h1 style={{ fontSize: 28, margin: 0 }}>Something went wrong</h1>
        <p style={{ margin: 0, color: "#737373" }}>The site failed to load. Please try again.</p>
        <button
          type="button"
          onClick={reset}
          style={{ padding: "10px 20px", borderRadius: 999, border: "1px solid #d4d4d4", background: "#0a0a0a", color: "#fafafa", cursor: "pointer" }}
        >
          Try again
        </button>
      </body>
    </html>
  );
}
