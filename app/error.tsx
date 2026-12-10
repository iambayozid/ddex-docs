"use client";

import { useEffect } from "react";
import { Button } from "@/components/ui/button";

export default function Error({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    console.error(error);
  }, [error]);

  return (
    <main className="flex flex-1 flex-col items-center justify-center gap-5 [grid-area:main] px-6 py-24 text-center">
      <h1 className="text-3xl font-semibold tracking-tight">Something went wrong</h1>
      <p className="max-w-md text-fd-muted-foreground">
        This page failed to load. Try again, or use search to find what you need.
      </p>
      <Button onClick={reset} className="mt-4 rounded-full">
        Try again
      </Button>
    </main>
  );
}
