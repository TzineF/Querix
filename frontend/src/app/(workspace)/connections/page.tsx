
"use client";

import {
  Database,
  ShieldCheck,
  RefreshCw,
  Activity,
} from "lucide-react";

import { authClient } from "@/lib/auth/client";
import { useConnectionStatus } from "@/hooks/use-monitoring";

import { ConnectionForm } from "@/components/connections/connection-form";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";


export default function ConnectionsPage() {

  const { data: session, isPending } =
    authClient.useSession();

  const connection = useConnectionStatus(
    session?.user?.id ?? ""
  );

  if (isPending) {
    return <p className="p-6">Loading session...</p>;
  }

  if (!session?.user?.id) {
    return <p className="p-6">Please sign in.</p>;
  }

  const data = connection.data;

  const connected = data?.status === "connected";

  const details = [
    {
      label: "Database",
      value: data?.database ?? "—",
    },
    {
      label: "Database engine",
      value: data?.database_type ?? "—",
    },
    {
      label: "Connection latency",
      value: data?.latency_ms != null
        ? `${data.latency_ms} ms`
        : "—",
    },
    {
      label: "Access mode",
      value: data?.read_only === true
        ? "Read-only"
        : data?.read_only === false
          ? "Read-write"
          : "Unknown",
    },
    {
      label: "SSL configuration",
      value: data?.ssl_mode ?? "—",
    },
  ];

  return (
    <div className="mx-auto max-w-5xl space-y-6 p-6">

      <div>
        <h1 className="text-2xl font-semibold">
          Connections
        </h1>

        <p className="mt-1 text-sm text-muted-foreground">
          Connect your own PostgreSQL database and check its status.
        </p>
      </div>

      <ConnectionForm userId={session.user.id} />

      <Card className="gap-5 p-6">

        <div className="flex flex-wrap items-center justify-between gap-4">

          <div className="flex items-center gap-3">

            <div className="rounded-xl bg-secondary p-3">
              <Database className="size-6 text-primary" />
            </div>

            <div>
              <h2 className="font-semibold">
                {data?.database ?? "Connected database"}
              </h2>

              <p className="text-xs text-muted-foreground">
                PostgreSQL connection
              </p>
            </div>

          </div>

          <Badge
            variant={
              data?.status === "disconnected"
                ? "destructive"
                : "secondary"
            }
            className={connected ? "text-success" : ""}
          >
            {connection.isFetching
              ? "Checking..."
              : data?.status ?? "Unknown"}
          </Badge>

        </div>

        <div className="divide-y divide-border">

          {details.map((item) => (
            <div
              key={item.label}
              className="flex items-center justify-between gap-3 py-4"
            >
              <span className="text-sm text-muted-foreground">
                {item.label}
              </span>

              <span className="text-sm font-medium">
                {item.value}
              </span>
            </div>
          ))}

        </div>

        {(data?.error || connection.isError) && (
          <p className="rounded-lg bg-destructive/10 p-3 text-sm text-destructive">
            {data?.error ?? connection.error?.message}
          </p>
        )}

        <Button
          className="w-fit"
          onClick={() => connection.refetch()}
          disabled={connection.isFetching}
        >
          <RefreshCw
            className={`mr-2 size-4 ${
              connection.isFetching ? "animate-spin" : ""
            }`}
          />
          Test connection
        </Button>

      </Card>

      <div className="grid gap-4 sm:grid-cols-2">

        <Card className="gap-3 p-5">
          <ShieldCheck className="size-6 text-primary" />

          <h3 className="font-medium">
            Database protection
          </h3>

          <p className="text-sm text-muted-foreground">
            {data?.read_only === true
              ? "The tested transaction is read-only."
              : "Read-only access has not been confirmed."}
          </p>
        </Card>

        <Card className="gap-3 p-5">
          <Activity className="size-6 text-primary" />

          <h3 className="font-medium">
            Connection monitoring
          </h3>

          <p className="text-sm text-muted-foreground">
            Test the connection to retrieve its current
            availability and response time.
          </p>
        </Card>

      </div>

    </div>
  );
}
