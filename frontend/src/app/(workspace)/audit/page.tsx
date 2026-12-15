
"use client";

import { useState } from "react";

import {
  ShieldCheck,
  RefreshCw,
} from "lucide-react";

import { authClient } from "@/lib/auth/client";
import { useAuditLogs } from "@/hooks/use-workspace";

import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";


export default function AuditPage() {

  const { data: session, isPending } =
    authClient.useSession();

  if (isPending) {
    return <p className="p-6">Loading...</p>;
  }

  if (!session?.user?.id) {
    return <p className="p-6">Please sign in.</p>;
  }

  return (
    <AuditWorkspace
      key={session.user.id}
      userId={session.user.id}
    />
  );
}


function AuditWorkspace({
  userId,
}: {
  userId: string;
}) {

  const [page, setPage] = useState(0);

  const logs = useAuditLogs(userId, page * 50);

  const entries = logs.data ?? [];

  return (
    <div className="mx-auto max-w-5xl space-y-6 p-6">

      <div className="flex items-center justify-between gap-3">

        <div>
          <h1 className="text-2xl font-semibold">
            Audit logs
          </h1>

          <p className="mt-1 text-sm text-muted-foreground">
            Review recorded activity on your account.
          </p>
        </div>

        <Button
          variant="outline"
          disabled={logs.isFetching}
          onClick={() => logs.refetch()}
        >
          <RefreshCw
            className={`mr-2 size-4 ${
              logs.isFetching ? "animate-spin" : ""
            }`}
          />
          Refresh
        </Button>

      </div>

      {logs.isPending && (
        <p>Loading activity...</p>
      )}

      {logs.isError && (
        <p className="text-destructive">
          {logs.error.message}
        </p>
      )}

      {logs.isSuccess && entries.length === 0 && (
        <Card className="p-10 text-center">
          No audit events found.
        </Card>
      )}

      <div className="space-y-3">

        {entries.map((item) => (
          <Card
            key={item.id}
            className="gap-3 p-5"
          >

            <div className="flex items-center justify-between gap-3">

              <div className="flex items-center gap-3">

                <ShieldCheck className="size-5 text-primary" />

                <div>

                  <p className="text-sm font-medium">
                    {item.action}
                  </p>

                  <p className="text-xs text-muted-foreground">
                    {new Date(
                      item.created_at
                    ).toLocaleString()}
                  </p>

                </div>

              </div>

              {typeof item.details?.status === "string" && (
                <Badge
                  variant={
                    item.details.status === "failed"
                      ? "destructive"
                      : "secondary"
                  }
                >
                  {item.details.status}
                </Badge>
              )}

            </div>

            {item.details && (
              <pre className="overflow-x-auto rounded-lg bg-background p-3 text-xs">
                {JSON.stringify(item.details, null, 2)}
              </pre>
            )}

          </Card>
        ))}

      </div>

      <div className="flex items-center justify-between">

        <p className="text-sm text-muted-foreground">
          Page {page + 1}
        </p>

        <div className="flex gap-2">

          <Button
            variant="outline"
            disabled={page === 0}
            onClick={() => setPage(page - 1)}
          >
            Previous
          </Button>

          <Button
            variant="outline"
            disabled={entries.length < 50}
            onClick={() => setPage(page + 1)}
          >
            Next
          </Button>

        </div>

      </div>

    </div>
  );
}
