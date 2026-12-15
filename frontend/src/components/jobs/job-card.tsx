
"use client";

import { useState } from "react";

import {
  ChevronDown,
  ChevronUp,
  Clock,
  Trash2,
  RefreshCw,
  Loader2,
  AlertCircle,
} from "lucide-react";

import { Button } from "@/components/ui/button";

import {
  QueryResult,
} from "@/components/results/query-result";

import {
  JobStatus,
} from "@/components/jobs/job-status";

import type {
  TrackedJob,
} from "@/lib/job-storage";

import type {
  JobStatusResponse,
} from "@/types/api";

interface JobCardProps {
  job: TrackedJob;
  data?: JobStatusResponse;
  isFetching: boolean;
  error?: string;
  onRefresh: () => void;
  onRemove: () => void;
}

export function JobCard({
  job,
  data,
  isFetching,
  error,
  onRefresh,
  onRemove,
}: JobCardProps) {
  const [expanded, setExpanded] =
    useState(false);

  const [removeError, setRemoveError] =
    useState("");

  const status = data?.status;

  const queryFailed =
    data?.result?.status === "failed";

  const hasResult =
    status === "SUCCESS" &&
    Boolean(data?.result);

  function handleRemove() {
    const confirmed = window.confirm(
      "Remove this job from your browser history? This will not cancel the background task."
    );

    if (!confirmed) return;

    try {
      onRemove();
    } catch {
      setRemoveError(
        "Unable to update browser storage."
      );
    }
  }

  return (
    <div className="space-y-4 rounded-xl border border-border bg-card p-5">

      <div className="flex flex-wrap items-start justify-between gap-3">

        <div className="min-w-0 flex-1">

          <p className="break-words text-sm font-medium">
            {job.question}
          </p>

          <div className="mt-2 flex flex-wrap items-center gap-2 text-xs text-muted-foreground">

            <Clock className="size-3.5" />

            <span>
              {new Date(
                job.created_at
              ).toLocaleString()}
            </span>

            {job.delay_seconds > 0 && (
              <span>
                · {job.delay_seconds}s delay
              </span>
            )}

          </div>

        </div>

        <JobStatus
          status={status}
          queryFailed={queryFailed}
        />

      </div>

      <p className="break-all font-mono text-xs text-muted-foreground">
        Job ID: {job.id}
      </p>

      {status === "PENDING" && !error && (
        <p className="text-xs text-muted-foreground">
          Waiting for execution or scheduled delay.
        </p>
      )}

      {status === "STARTED" && !error && (
        <div className="flex items-center gap-2 text-xs text-muted-foreground">

          <Loader2 className="size-3.5 animate-spin" />

          SQLAgent is processing your query.

        </div>
      )}

      {error && (
        <div
          role="alert"
          className="flex items-start gap-2 rounded-lg border border-destructive/20 bg-destructive/5 p-3 text-sm text-destructive"
        >

          <AlertCircle className="size-4 shrink-0" />

          <span>{error}</span>

        </div>
      )}

      {data?.error && (
        <p
          role="alert"
          className="text-sm text-destructive"
        >
          {data.error}
        </p>
      )}

      {removeError && (
        <p className="text-sm text-destructive">
          {removeError}
        </p>
      )}

      <div className="flex flex-wrap items-center gap-2 border-t border-border pt-3">

        {hasResult && (
          <Button
            variant="outline"
            size="sm"
            onClick={() =>
              setExpanded(!expanded)
            }
          >

            {expanded ? (
              <ChevronUp className="mr-1 size-4" />
            ) : (
              <ChevronDown className="mr-1 size-4" />
            )}

            {expanded
              ? "Hide result"
              : "View result"}

          </Button>
        )}

        <Button
          variant="ghost"
          size="sm"
          disabled={isFetching}
          onClick={onRefresh}
        >

          <RefreshCw
            className={`mr-1 size-4 ${
              isFetching
                ? "animate-spin"
                : ""
            }`}
          />

          Refresh

        </Button>

        <Button
          variant="ghost"
          size="sm"
          onClick={handleRemove}
          className="ml-auto text-muted-foreground hover:text-destructive"
        >

          <Trash2 className="mr-1 size-4" />

          Remove

        </Button>

      </div>

      {expanded && data?.result && (
        <div className="border-t border-border pt-4">

          <QueryResult
            result={data.result}
          />

        </div>
      )}

    </div>
  );
}
