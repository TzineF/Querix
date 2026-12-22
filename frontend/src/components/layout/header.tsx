"use client";

import { usePathname } from "next/navigation";
import { Menu, Database } from "lucide-react";

import { Button } from "@/components/ui/button";
import { ThemeToggle } from "@/components/layout/theme-toggle";

import {
  Sheet,
  SheetContent,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet";

import { useState } from "react";
import { Sidebar } from "@/components/layout/sidebar";
import { navigation } from "@/lib/navigation";
import { authClient } from "@/lib/auth/client";
import { useConnection } from "@/hooks/use-monitoring";

export function Header() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);

  const { data: session } = authClient.useSession();
  const { data: connection } = useConnection(
    session?.user?.id ?? ""
  );

  const currentPage = navigation.find(
    (item) => item.href === pathname
  );

  return (
    <header className="flex h-16 shrink-0 items-center justify-between border-b border-border px-4 md:px-6">

      <div className="flex items-center gap-3">

        <Sheet open={open} onOpenChange={setOpen}>
          <SheetTrigger asChild>
            <Button
              variant="ghost"
              size="icon"
              className="md:hidden"
              aria-label="Open navigation"
            >
              <Menu size={20} />
            </Button>
          </SheetTrigger>

          <SheetContent
            side="left"
            className="w-64 p-0"
          >
            <SheetTitle className="sr-only">
              Navigation
            </SheetTitle>

            <Sidebar onNavigate={() => setOpen(false)} />
          </SheetContent>
        </Sheet>

        <span className="text-sm text-muted-foreground">
          Workspace
        </span>

        <span className="text-muted-foreground">/</span>

        <span className="text-sm font-medium">
          {currentPage?.title ?? "Querix"}
        </span>

      </div>

      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2 text-xs text-muted-foreground">
          <Database size={15} />

          <span>{connection?.database ?? "—"}</span>

          {connection?.source === "demo" && (
            <span className="hidden sm:inline">
              · Demo
            </span>
          )}
        </div>

        <ThemeToggle />
      </div>

    </header>
  );
}
