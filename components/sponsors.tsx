import Image from "next/image";
import { ArrowUpRight } from "lucide-react";
import { siteConfig, type Sponsor } from "@/lib/site-config";
import { cn } from "@/lib/utils";

export function Sponsors({ className }: { className?: string }) {
  const sponsors: Sponsor[] = siteConfig.sponsors;
  if (sponsors.length === 0) return null;

  return (
    <aside aria-label="Sponsored" className={cn("flex flex-col gap-2", className)}>
      <p className="text-xs font-medium uppercase tracking-wide text-fd-muted-foreground">
        Sponsored
      </p>
      {sponsors.map((sponsor) => (
        <SponsorCard key={sponsor.name} sponsor={sponsor} />
      ))}
    </aside>
  );
}

function SponsorCard({ sponsor }: { sponsor: Sponsor }) {
  const logo = { width: 124, height: 28 } as const;

  return (
    <a
      href={sponsor.href}
      target="_blank"
      rel="sponsored noopener"
      className="group flex flex-col gap-2 rounded-lg border bg-fd-card p-3 text-sm transition-colors hover:bg-fd-accent/60"
    >
      <Image
        {...logo}
        alt={sponsor.name}
        src={sponsor.logo}
        className={cn("h-5 w-auto self-start", sponsor.logoDark && "dark:hidden")}
      />
      {sponsor.logoDark && (
        <Image
          {...logo}
          alt={sponsor.name}
          src={sponsor.logoDark}
          className="hidden h-5 w-auto self-start dark:block"
        />
      )}
      <p className="font-medium text-fd-foreground">{sponsor.title}</p>
      <p className="text-xs text-fd-muted-foreground">{sponsor.description}</p>
      <span className="inline-flex items-center gap-1 text-xs font-medium text-fd-foreground">
        {sponsor.cta}
        <ArrowUpRight className="size-3.5 transition-transform group-hover:-translate-y-0.5 group-hover:translate-x-0.5" />
      </span>
    </a>
  );
}
