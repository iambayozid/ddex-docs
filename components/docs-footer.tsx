"use client";

import { useTranslations } from "@fuma-translate/react";
import { usePathname } from "fumadocs-core/framework";
import Link from "fumadocs-core/link";
import type * as PageTree from "fumadocs-core/page-tree";
import { useFooterItems } from "fumadocs-ui/utils/use-footer-items";
import { ChevronLeft, ChevronRight } from "lucide-react";
import Image from "next/image";
import { type ComponentProps, useMemo } from "react";
import { cn } from "@/lib/utils";
import { isActive } from "@/lib/urls";
import { siteConfig } from "@/lib/site-config";

type Item = Pick<PageTree.Item, "name" | "description" | "url">;

export interface FooterProps extends ComponentProps<"div"> {
  /**
   * Items including information for the next and previous page
   */
  items?: {
    previous?: Item;
    next?: Item;
  };
}

export function Footer({ items, children, className, ...props }: FooterProps) {
  const footerList = useFooterItems();
  const pathname = usePathname();
  const { previous, next } = useMemo(() => {
    if (items) return items;

    const index = footerList.findIndex((item) => isActive(item.url, pathname));

    if (index === -1) return {};
    return {
      previous: footerList[index - 1],
      next: footerList[index + 1],
    };
  }, [footerList, items, pathname]);

  return (
    <>
      <div
        className={cn(
          "@container mt-8 grid gap-4 border-t pt-4",
          previous && next ? "grid-cols-2" : "grid-cols-1",
          className,
        )}
        {...props}
      >
        {previous && <FooterItem item={previous} index={0} />}
        {next && <FooterItem item={next} index={1} />}
      </div>
      {children}
      <Credit />
    </>
  );
}

function FooterItem({ item, index }: { item: Item; index: 0 | 1 }) {
  const t = useTranslations({ note: "pagination" });
  const Icon = index === 0 ? ChevronLeft : ChevronRight;

  return (
    <Link
      href={item.url}
      className={cn(
        "flex flex-col gap-2 rounded-lg p-3 transition-colors hover:bg-fd-accent/80 hover:text-fd-accent-foreground @max-lg:col-span-full",
        index === 1 && "text-end",
      )}
    >
      <div
        className={cn(
          "inline-flex items-center gap-1.5 truncate text-xs font-medium text-fd-muted-foreground",
          index === 1 && "flex-row-reverse",
        )}
      >
        <Icon className="-mx-1 size-4 shrink-0 rtl:rotate-180" />
        <p>{index === 0 ? t("Previous Page") : t("Next Page")}</p>
      </div>
      <p className="text-sm">{item.name}</p>
    </Link>
  );
}

function Credit() {
  const { credit } = siteConfig;
  const logo = { width: 124, height: 28 } as const;

  return (
    <div className="mt-6 flex flex-wrap items-center justify-between gap-3 border-t pt-4 text-xs text-fd-muted-foreground">
      <a
        href={credit.href}
        target="_blank"
        rel="noopener"
        className="inline-flex items-center gap-2 transition-colors hover:text-fd-foreground"
      >
        <span>Developed by</span>
        <Image {...logo} alt={credit.name} src={credit.logo} className="h-5 w-auto dark:hidden" />
        <Image {...logo} alt={credit.name} src={credit.logoDark} className="hidden h-5 w-auto dark:block" />
      </a>
      <span>Unofficial guide. Not affiliated with DDEX.</span>
    </div>
  );
}
