
"use client";

import Link from "next/link";

import {
  Database,
  CheckCircle2,
  XCircle,
  MessageSquare,
  ArrowUpRight,
  RefreshCw,
} from "lucide-react";

import { authClient } from "@/lib/auth/client";
import { useDashboard } from "@/hooks/use-history";

import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";


export default function OverviewPage() {

  const { data: session, isPending } =
    authClient.useSession();

  if (isPending) {
    return <p>Loading session...</p>;
  }

  if (!session?.user?.id) {
    return <p>Please sign in.</p>;
  }

  return (
    <OverviewWorkspace
      key={session.user.id}
      userId={session.user.id}
    />
  );
}


function OverviewWorkspace({
  userId,
}: {
  userId: string;
}) {

  const dashboard = useDashboard(userId);

  if (dashboard.isPending) {
    return (
      <div className="p-6 text-muted-foreground">
        Loading dashboard...
      </div>
    );
  }

  if (dashboard.isError) {
    return (
      <div className="space-y-3 p-6">
        <p className="text-destructive">
          {dashboard.error.message}
        </p>
        <Button onClick={() => dashboard.refetch()}>
          Try again
        </Button>
      </div>
    );
  }

  const data = dashboard.data;

  const stats = [
    {
      label: "Total queries",
      value: data.total_queries,
      icon: Database,
      color: "text-primary",
    },
    {
      label: "Successful queries",
      value: data.successful_queries,
      icon: CheckCircle2,
      color: "text-success",
    },
    {
      label: "Failed queries",
      value: data.failed_queries,
      icon: XCircle,
      color: "text-destructive",
    },
    {
      label: "Conversations",
      value: data.total_conversations,
      icon: MessageSquare,
      color: "text-info",
    },
  ];

  return (
    <div className="mx-auto max-w-6xl space-y-6 p-6">

      <div className="flex flex-wrap items-center justify-between gap-4">

        <div>
          <h1 className="text-2xl font-semibold">
            Overview
          </h1>

          <p className="mt-1 text-sm text-muted-foreground">
            Monitor your database query activity.
          </p>
        </div>

        <Button
          variant="outline"
          disabled={dashboard.isFetching}
          onClick={() => dashboard.refetch()}
        >
          <RefreshCw
            className={`mr-2 size-4 ${
              dashboard.isFetching
                ? "animate-spin"
                : ""
            }`}
          />
          Refresh
        </Button>

      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">

        {stats.map((stat) => (
          <Card
            key={stat.label}
            className="gap-3 p-5"
          >

            <div className="flex items-center justify-between">

              <span className="text-sm text-muted-foreground">
                {stat.label}
              </span>

              <stat.icon
                className={`size-5 ${stat.color}`}
              />

            </div>

            <p className="text-3xl font-semibold">
              {stat.value.toLocaleString()}
            </p>

          </Card>
        ))}

      </div>

      <Card className="gap-4 p-6">

        <div className="flex items-center justify-between">

          <div>
            <p className="font-medium">
              Query success rate
            </p>

            <p className="text-xs text-muted-foreground">
              Successful queries out of all recorded queries
            </p>
          </div>

          <p className="text-2xl font-semibold text-success">
            {data.total_queries
              ? `${data.success_rate.toFixed(1)}%`
              : "—"}
          </p>

        </div>

        <div className="h-3 overflow-hidden rounded-full bg-muted">

          <div
            className="h-full rounded-full bg-success transition-all"
            style={{
              width: `${data.success_rate}%`,
            }}
          />

        </div>

      </Card>

      <Card className="gap-4 p-6">

        <div className="flex items-center justify-between">

          <h2 className="font-semibold">
            Recent activity
          </h2>

          <Link
            href="/history"
            className="flex items-center gap-1 text-sm text-primary hover:underline"
          >
            View history
            <ArrowUpRight className="size-4" />
          </Link>

        </div>

        {data.recent_queries.length === 0 && (
          <p className="py-8 text-center text-sm text-muted-foreground">
            No queries recorded yet.
          </p>
        )}

        <div className="divide-y divide-border">

          {data.recent_queries.map((item) => (
            <Link
              key={item.id}
              href={`/ask?conversation_id=${encodeURIComponent(item.conversation_id)}`}
              className="flex items-center justify-between gap-4 py-4 hover:text-primary"
            >

              <div className="min-w-0">

                <p className="truncate text-sm font-medium">
                  {item.question}
                </p>

                <p className="mt-1 text-xs text-muted-foreground">
                  {new Date(
                    item.created_at
                  ).toLocaleString()}
                </p>

              </div>

              <Badge
                variant={
                  item.status === "failed"
                    ? "destructive"
                    : "secondary"
                }
                className={
                  item.status === "completed"
                    ? "text-success"
                    : ""
                }
              >
                {item.status}
              </Badge>

            </Link>
          ))}

        </div>

      </Card>

      <Link
        href="/ask"
        className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground"
      >
        Ask a new query
        <ArrowUpRight className="size-4" />
      </Link>

    </div>
  );
}
