
"use client";

import { useState, type FormEvent } from "react";

import {
  Bookmark,
  Play,
  Trash2,
  Copy,
} from "lucide-react";

import { authClient } from "@/lib/auth/client";
import { getAccessToken } from "@/lib/auth/token";
import { api } from "@/lib/api";

import {
  useSavedQueries,
  useCreateSavedQuery,
  useDeleteSavedQuery,
} from "@/hooks/use-workspace";

import {
  useMutation,
  useQueryClient,
} from "@tanstack/react-query";

import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";

import { QueryResult } from "@/components/results/query-result";


export default function SavedQueriesPage() {

  const { data: session, isPending } =
    authClient.useSession();

  if (isPending) {
    return <p className="p-6">Loading...</p>;
  }

  if (!session?.user?.id) {
    return <p className="p-6">Please sign in.</p>;
  }

  return (
    <SavedWorkspace
      key={session.user.id}
      userId={session.user.id}
    />
  );
}


function SavedWorkspace({
  userId,
}: {
  userId: string;
}) {

  const [title, setTitle] = useState("");
  const [question, setQuestion] = useState("");
  const [copied, setCopied] = useState("");
  const [copyError, setCopyError] = useState("");

  const client = useQueryClient();

  const saved = useSavedQueries(userId);
  const create = useCreateSavedQuery(userId);
  const remove = useDeleteSavedQuery(userId);

  const execute = useMutation({

    mutationFn: async (question: string) => {

      const token = await getAccessToken();

      return api.executeQuery(
        {
          question,
          max_retries: 2,
        },
        token
      );
    },

    onSuccess: () => {
      client.invalidateQueries({
        queryKey: ["audit-logs", userId],
      });
    },
  });


  function handleSave(event: FormEvent) {

    event.preventDefault();

    if (!title.trim() || !question.trim()) return;

    create.mutate(
      {
        title: title.trim(),
        question: question.trim(),
      },
      {
        onSuccess: () => {
          setTitle("");
          setQuestion("");
        },
      }
    );
  }


  async function copyQuestion(
    id: string,
    question: string
  ) {

    setCopyError("");

    try {
      await navigator.clipboard.writeText(question);
      setCopied(id);
    } catch {
      setCopyError("Unable to copy question.");
    }
  }


  return (
    <div className="mx-auto max-w-5xl space-y-6 p-6">

      <div>
        <h1 className="text-2xl font-semibold">
          Saved queries
        </h1>

        <p className="mt-1 text-sm text-muted-foreground">
          Save and reuse frequently asked questions.
        </p>
      </div>

      <Card className="gap-4 p-6">

        <h2 className="font-semibold">
          Create saved query
        </h2>

        <form
          onSubmit={handleSave}
          className="space-y-3"
        >

          <Input
            placeholder="Query title"
            value={title}
            maxLength={200}
            onChange={(e) => setTitle(e.target.value)}
          />

          <Textarea
            placeholder="Enter your database question..."
            value={question}
            maxLength={4000}
            onChange={(e) => setQuestion(e.target.value)}
          />

          <Button
            type="submit"
            disabled={
              create.isPending ||
              !title.trim() ||
              !question.trim()
            }
          >
            <Bookmark className="mr-2 size-4" />

            {create.isPending
              ? "Saving..."
              : "Save query"}
          </Button>

        </form>

        {create.isError && (
          <p className="text-sm text-destructive">
            {create.error.message}
          </p>
        )}

      </Card>

      {saved.isPending && (
        <p>Loading saved queries...</p>
      )}

      {saved.isError && (
        <p className="text-destructive">
          {saved.error.message}
        </p>
      )}

      {remove.isError && (
        <p className="text-destructive">
          {remove.error.message}
        </p>
      )}

      {copyError && (
        <p className="text-destructive">
          {copyError}
        </p>
      )}

      {saved.isSuccess && saved.data.length === 0 && (
        <Card className="p-10 text-center">
          No saved queries yet.
        </Card>
      )}

      <div className="grid gap-4 md:grid-cols-2">

        {saved.data?.map((item) => (
          <Card
            key={item.id}
            className="gap-4 p-5"
          >

            <h3 className="break-words font-semibold">
              {item.title}
            </h3>

            <p className="break-words text-sm text-muted-foreground">
              {item.question}
            </p>

            <div className="flex flex-wrap gap-2">

              <Button
                size="sm"
                disabled={execute.isPending}
                onClick={() => execute.mutate(item.question)}
              >
                <Play className="mr-1 size-4" />
                Run
              </Button>

              <Button
                size="sm"
                variant="outline"
                onClick={() =>
                  copyQuestion(item.id, item.question)
                }
              >
                <Copy className="mr-1 size-4" />

                {copied === item.id
                  ? "Copied"
                  : "Copy"}
              </Button>

              <Button
                size="sm"
                variant="ghost"
                disabled={remove.isPending}
                onClick={() => {

                  if (window.confirm("Delete saved query?")) {
                    remove.mutate(item.id);
                  }

                }}
              >
                <Trash2 className="size-4 text-destructive" />
              </Button>

            </div>

          </Card>
        ))}

      </div>

      {execute.isPending && (
        <p className="text-muted-foreground">
          Executing saved query...
        </p>
      )}

      {execute.isError && (
        <p className="text-destructive">
          {execute.error.message}
        </p>
      )}

      {execute.isSuccess && (
        <div className="space-y-3">

          <h2 className="font-semibold">
            Query result
          </h2>

          <QueryResult result={execute.data} />

        </div>
      )}

    </div>
  );
}
