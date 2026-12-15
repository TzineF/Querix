
"use client";

import { useState } from "react";

import {
  Zap,
  Loader2,
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";

import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

import type { JobRequest } from "@/types/api";

interface JobFormProps {
  onSubmit: (
    request: JobRequest
  ) => Promise<void>;

  isPending: boolean;
  error?: string;
}

export function JobForm({
  onSubmit,
  isPending,
  error,
}: JobFormProps) {
  const [question, setQuestion] =
    useState("");

  const [delay, setDelay] =
    useState("0");

  async function handleSubmit() {
    const value = question.trim();

    if (!value || isPending) return;

    try {
      await onSubmit({
        question: value,
        max_retries: 2,
        delay_seconds: Number(delay),
      });

      setQuestion("");
      setDelay("0");
    } catch {
      // The parent displays the submission error.
    }
  }

  return (
    <div className="space-y-5 rounded-xl border border-border bg-card p-5">

      <div className="flex items-center gap-3">

        <div className="rounded-lg bg-accent p-2.5">
          <Zap className="size-5 text-primary" />
        </div>

        <div>
          <h2 className="font-semibold">
            Submit background query
          </h2>

          <p className="text-xs text-muted-foreground">
            Execute a query without blocking
            your workspace.
          </p>
        </div>

      </div>

      <form
        className="space-y-4"
        onSubmit={(event) => {
          event.preventDefault();
          void handleSubmit();
        }}
      >

        <div className="space-y-2">

          <label
            htmlFor="job-question"
            className="text-sm font-medium"
          >
            Question
          </label>

          <Textarea
            id="job-question"
            value={question}
            onChange={(event) =>
              setQuestion(event.target.value)
            }
            disabled={isPending}
            maxLength={4000}
            placeholder="What would you like to know about your database?"
            className="min-h-24 resize-y"
          />

          <p className="text-right text-xs text-muted-foreground">
            {question.length}/4000
          </p>

        </div>

        <div className="space-y-2">

          <label
            htmlFor="job-delay"
            className="text-sm font-medium"
          >
            Execution delay
          </label>

          <Select
            value={delay}
            onValueChange={setDelay}
            disabled={isPending}
          >

            <SelectTrigger
              id="job-delay"
              className="w-full md:w-64"
            >
              <SelectValue />
            </SelectTrigger>

            <SelectContent>
              <SelectItem value="0">
                Immediately
              </SelectItem>

              <SelectItem value="30">
                After 30 seconds
              </SelectItem>

              <SelectItem value="60">
                After 1 minute
              </SelectItem>

              <SelectItem value="120">
                After 2 minutes
              </SelectItem>

              <SelectItem value="300">
                After 5 minutes
              </SelectItem>
            </SelectContent>

          </Select>

          <p className="text-xs text-muted-foreground">
            The job will become eligible for
            execution after the selected delay.
          </p>

        </div>

        {error && (
          <p
            role="alert"
            className="text-sm text-destructive"
          >
            {error}
          </p>
        )}

        <Button
          type="submit"
          disabled={
            !question.trim() || isPending
          }
          className="w-full md:w-auto"
        >

          {isPending ? (
            <Loader2 className="mr-2 size-4 animate-spin" />
          ) : (
            <Zap className="mr-2 size-4" />
          )}

          {isPending
            ? "Submitting..."
            : "Submit job"}

        </Button>

      </form>

    </div>
  );
}
