
"use client";

import { Suspense } from "react";
import Link from "next/link";

import {
  usePathname,
  useSearchParams,
} from "next/navigation";

import {
  Database,
  Plus,
  MessageSquare,
  Loader2,
} from "lucide-react";

import { navigation } from "@/lib/navigation";
import { cn } from "@/lib/utils";

import { UserProfile } from "@/components/auth/user-profile";

import {
  useConversations,
} from "@/hooks/use-conversations";

interface SidebarProps {
  onNavigate?: () => void;
}

function RecentConversations({
  onNavigate,
}: SidebarProps) {
  const searchParams = useSearchParams();
  const pathname = usePathname();

  const activeId = searchParams.get("conversation_id");

  const {
    data: conversations = [],
    isPending,
    isError,
    refetch,
  } = useConversations();

  return (
    <div className="mt-8 min-h-0 flex-1 overflow-y-auto px-3">
      <p className="px-2 pb-3 text-xs font-medium tracking-wider text-muted-foreground">
        RECENT CONVERSATIONS
      </p>

      {isPending && (
        <div className="flex items-center gap-2 px-2 text-xs text-muted-foreground">
          <Loader2 className="size-3 animate-spin" />
          Loading conversations...
        </div>
      )}

      {isError && (
        <button
          type="button"
          onClick={() => refetch()}
          className="px-2 text-xs text-destructive"
        >
          Could not load conversations. Retry
        </button>
      )}

      {!isPending &&
        !isError &&
        conversations.length === 0 && (
          <p className="px-2 text-xs text-muted-foreground">
            No conversations yet.
          </p>
        )}

      <div className="space-y-1">
        {conversations.map((conversation) => {
          const active =
            pathname === "/ask" &&
            activeId === conversation.id;

          return (
            <Link
              key={conversation.id}
              href={`/ask?conversation_id=${encodeURIComponent(
                conversation.id
              )}`}
              onClick={onNavigate}
              aria-current={active ? "page" : undefined}
              title={conversation.title}
              className={cn(
                "flex items-center gap-2 rounded-lg px-3 py-2 text-sm transition-colors",
                active
                  ? "bg-sidebar-accent text-sidebar-accent-foreground"
                  : "text-muted-foreground hover:bg-accent hover:text-foreground"
              )}
            >
              <MessageSquare className="size-4 shrink-0" />

              <span className="truncate">
                {conversation.title}
              </span>
            </Link>
          );
        })}
      </div>
    </div>
  );
}

export function Sidebar({
  onNavigate,
}: SidebarProps) {
  const pathname = usePathname();

  return (
    <aside className="flex h-full w-64 shrink-0 flex-col border-r border-sidebar-border bg-sidebar text-sidebar-foreground">

      <div className="flex items-center gap-3 px-5 py-6">
        <div className="rounded-lg bg-brand-royal p-2 text-white">
          <Database size={22} />
        </div>

        <span className="text-xl font-semibold tracking-tight">
          Querix
        </span>
      </div>

      <div className="px-4 pb-6">
        <Link
          href="/ask"
          onClick={onNavigate}
          className="flex w-full items-center gap-2 rounded-lg bg-brand-royal px-4 py-2.5 text-sm font-medium text-white transition-colors hover:bg-brand-purple"
        >
          <Plus size={18} />
          New query
        </Link>
      </div>

      <div className="px-5 pb-2 text-xs font-medium tracking-wider text-muted-foreground">
        WORKSPACE
      </div>

      <nav className="space-y-1 px-3">
        {navigation.map((item) => {
          const active =
            pathname === item.href ||
            pathname.startsWith(`${item.href}/`);

          return (
            <Link
              key={item.href}
              href={item.href}
              onClick={onNavigate}
              aria-current={active ? "page" : undefined}
              className={cn(
                "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition-colors",
                active
                  ? "bg-sidebar-accent text-sidebar-accent-foreground"
                  : "text-muted-foreground hover:bg-accent hover:text-foreground"
              )}
            >
              <item.icon size={18} />
              {item.title}
            </Link>
          );
        })}
      </nav>

      <Suspense
        fallback={
          <p className="mt-8 px-5 text-xs text-muted-foreground">
            Loading conversations...
          </p>
        }
      >
        <RecentConversations
          onNavigate={onNavigate}
        />
      </Suspense>

      <div className="mt-auto border-t border-sidebar-border p-4">

        <UserProfile />

        <div className="mt-4 border-t border-sidebar-border pt-3 text-center">
          <p className="text-xs text-muted-foreground">
            Developed by{" "}
            <span className="font-medium text-primary">
              Tahmid
            </span>
          </p>
        </div>

      </div>
    </aside>
  );
}
