
"use client";

import {
  Clock,
  Loader2,
  CheckCircle2,
  XCircle,
  RefreshCw,
  Ban,
} from "lucide-react";

import { cn } from "@/lib/utils";

import type {
  JobStatusResponse,
} from "@/types/api";

interface JobStatusProps {
  status?: JobStatusResponse["status"];
  queryFailed?: boolean;
}

export function JobStatus({
  status,
  queryFailed = false,
}: JobStatusProps) {
  const states = {
    PENDING: {
      label: "Pending",
      icon: Clock,
      style:
        "border-border bg-muted text-muted-foreground",
    },

    STARTED: {
      label: "Running",
      icon: Loader2,
      style:
        "border-primary/20 bg-primary/10 text-primary",
    },

    SUCCESS: {
      label: "Completed",
      icon: CheckCircle2,
      style:
        "border-success/20 bg-success/10 text-success",
    },

    FAILURE: {
      label: "Failed",
      icon: XCircle,
      style:
        "border-destructive/20 bg-destructive/10 text-destructive",
    },

    RETRY: {
      label: "Retrying",
      icon: RefreshCw,
      style:
        "border-warning/20 bg-warning/10 text-warning",
    },

    REVOKED: {
      label: "Revoked",
      icon: Ban,
      style:
        "border-border bg-muted text-muted-foreground",
    },
  };

  const effectiveStatus =
    status === "SUCCESS" && queryFailed
      ? "FAILURE"
      : status;

  if (!effectiveStatus) {
    return (
      <span className="text-xs text-muted-foreground">
        Checking status...
      </span>
    );
  }

  const state = states[effectiveStatus];
  const Icon = state.icon;

  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-medium",
        state.style
      )}
    >
      <Icon
        className={cn(
          "size-3.5",
          (effectiveStatus === "STARTED" ||
            effectiveStatus === "RETRY") &&
            "animate-spin"
        )}
      />

      {status === "SUCCESS" && queryFailed
        ? "Query failed"
        : state.label}
    </span>
  );
}
