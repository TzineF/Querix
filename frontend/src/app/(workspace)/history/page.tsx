
"use client";

import { useState } from "react";
import Link from "next/link";

import {
  Search,
  History,
  RefreshCw,
  ChevronLeft,
  ChevronRight,
  ArrowUpRight,
} from "lucide-react";

import { authClient } from "@/lib/auth/client";
import { useHistory } from "@/hooks/use-history";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";

import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

type StatusFilter =
  | "all"
  | "completed"
  | "failed";

const PAGE_SIZE = 20;


export default function HistoryPage() {

  const { data: session, isPending } =
    authClient.useSession();

  if (isPending) {
    return <p>Loading session...</p>;
  }

  if (!session?.user?.id) {
    return <p>Please sign in.</p>;
  }

  return (
    <HistoryWorkspace
      key={session.user.id}
      userId={session.user.id}
    />
  );
}


function HistoryWorkspace({
  userId,
}: {
  userId: string;
}) {

  const [search, setSearch] = useState("");
  const [status, setStatus] =
    useState<StatusFilter>("all");

  const [page, setPage] = useState(0);

  const history = useHistory(userId, {
    search,
    query_status:
      status === "all" ? undefined : status,
    limit: PAGE_SIZE,
    offset: page * PAGE_SIZE,
  });

  const items = history.data?.items ?? [];
  const total = history.data?.total ?? 0;

  const totalPages = Math.max(
    1,
    Math.ceil(total / PAGE_SIZE)
  );

  return (
    <div className="mx-auto max-w-6xl space-y-6 p-6">

      <div className="flex flex-wrap items-center justify-between gap-4">

        <div>
          <h1 className="text-2xl font-semibold">
            Query history
          </h1>

          <p className="mt-1 text-sm text-muted-foreground">
            Browse and search your previous queries.
          </p>
        </div>

        <Button
          variant="outline"
          onClick={() => history.refetch()}
          disabled={history.isFetching}
        >
          <RefreshCw
            className={`mr-2 size-4 ${
              history.isFetching
                ? "animate-spin"
                : ""
            }`}
          />
          Refresh
        </Button>

      </div>

      <div className="flex flex-wrap gap-3">

        <div className="relative min-w-48 flex-1">

          <Search className="absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />

          <Input
            className="pl-9"
            placeholder="Search questions or SQL..."
            maxLength={200}
            value={search}
            onChange={(event) => {
              setSearch(event.target.value);
              setPage(0);
            }}
          />

        </div>

        <Select
          value={status}
          onValueChange={(value) => {
            setStatus(value as StatusFilter);
            setPage(0);
          }}
        >
          <SelectTrigger className="w-40">
            <SelectValue />
          </SelectTrigger>

          <SelectContent>
            <SelectItem value="all">
              All statuses
            </SelectItem>
            <SelectItem value="completed">
              Completed
            </SelectItem>
            <SelectItem value="failed">
              Failed
            </SelectItem>
          </SelectContent>
        </Select>

      </div>

      {history.isPending && (
        <p className="text-sm text-muted-foreground">
          Loading query history...
        </p>
      )}

      {history.isError && (
        <Card className="p-5 text-sm text-destructive">
          {history.error.message}
        </Card>
      )}

      {history.isSuccess && items.length === 0 && (
        <Card className="items-center gap-3 p-12 text-center">
          <History className="size-10 text-muted-foreground" />
          <p>No matching queries found.</p>
        </Card>
      )}

      <div className="space-y-3">

        {items.map((item) => (
          <Card
            key={item.id}
            className="gap-3 p-5"
          >

            <div className="flex items-start justify-between gap-3">

              <div className="min-w-0">

                <p className="break-words font-medium">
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

            </div>

            {item.sql && (
              <pre className="overflow-x-auto rounded-lg bg-background p-3 text-xs text-primary">
                {item.sql}
              </pre>
            )}

            <Link
              href={`/ask?conversation_id=${encodeURIComponent(item.conversation_id)}`}
              className="flex w-fit items-center gap-1 text-xs text-primary hover:underline"
            >
              Open conversation
              <ArrowUpRight className="size-3" />
            </Link>

          </Card>
        ))}

      </div>

      {history.isSuccess && (
        <div className="flex items-center justify-between">

          <p className="text-xs text-muted-foreground">
            {total} queries · Page {page + 1} of {totalPages}
          </p>

          <div className="flex gap-2">

            <Button
              variant="outline"
              size="icon"
              aria-label="Previous page"
              disabled={page === 0}
              onClick={() => setPage(page - 1)}
            >
              <ChevronLeft className="size-4" />
            </Button>

            <Button
              variant="outline"
              size="icon"
              aria-label="Next page"
              disabled={page + 1 >= totalPages}
              onClick={() => setPage(page + 1)}
            >
              <ChevronRight className="size-4" />
            </Button>

          </div>

        </div>
      )}

    </div>
  );
}
