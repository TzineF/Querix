
"use client";

import { Suspense, useState, useRef } from "react";

import {
  useRouter,
  useSearchParams,
} from "next/navigation";

import {
  useMutation,
  useQueryClient,
} from "@tanstack/react-query";

import {
  ArrowUp,
  Database,
  Sparkles,
  ChartNoAxesColumn,
  Table2,
  Loader2,
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";

import { getAccessToken } from "@/lib/auth/token";
import { api } from "@/lib/api";

import {
  conversationKeys,
  useConversationMessages,
} from "@/hooks/use-conversations";

import { useSchema } from "@/hooks/use-schema";

import { QueryResult } from "@/components/results/query-result";

import type {
  Message,
  QueryResponse,
  ExecutionResult,
  SchemaTable,
} from "@/types/api";

interface ChatTurn {
  id: string;
  question: string;
  result?: QueryResponse;
  error?: string;
}

interface SavedAnswer {
  explanation?: string | null;
  sql?: string | null;
  execution?: ExecutionResult | null;
  error?: string | null;
  status?: "completed" | "failed";
  provider?: string | null;
  model?: string | null;
  retry_count?: number;
}

function buildSuggestions(tables: SchemaTable[]) {
  if (tables.length === 0) {
    return [];
  }

  const pick = (index: number) =>
    tables[index % tables.length].name;

  return [
    {
      icon: Database,
      title: "Count records",
      question: `How many rows are in ${pick(0)}?`,
    },
    {
      icon: Table2,
      title: "Preview a table",
      question: `Show 10 rows from ${pick(1)}.`,
    },
    {
      icon: ChartNoAxesColumn,
      title: "Summarize data",
      question: `Summarize the data in ${pick(2)}.`,
    },
  ];
}

function restoreTurns(
  messages: Message[],
  conversationId: string | null
): ChatTurn[] {
  const turns: ChatTurn[] = [];

  for (const message of messages) {
    if (message.role === "user") {
      turns.push({
        id: message.id,
        question: message.content,
      });

      continue;
    }

    if (message.role !== "assistant") {
      continue;
    }

    const turn = turns[turns.length - 1];

    if (!turn || turn.result) {
      continue;
    }

    let answer: SavedAnswer;

    try {
      const parsed = JSON.parse(message.content);

      answer =
        parsed && typeof parsed === "object"
          ? parsed
          : { explanation: message.content };
    } catch {
      answer = {
        explanation: message.content,
      };
    }

    turn.result = {
      question: turn.question,

      status:
        answer.status ??
        (answer.error ? "failed" : "completed"),

      sql: answer.sql ?? null,
      explanation: answer.explanation ?? null,
      execution: answer.execution ?? null,
      error: answer.error ?? null,
      provider: answer.provider ?? null,
      model: answer.model ?? null,
      retry_count: answer.retry_count ?? 0,
      conversation_id: conversationId,
    };
  }

  return turns.map((turn) =>
    turn.result
      ? turn
      : {
          ...turn,
          error: "No saved assistant response.",
        }
  );
}

function ConversationChat({
  conversationId,
}: {
  conversationId: string | null;
}) {
  const router = useRouter();
  const queryClient = useQueryClient();

  const { data: schema } = useSchema();
  const suggestions = buildSuggestions(schema?.tables ?? []);

  const [question, setQuestion] = useState("");
  const [pendingTurn, setPendingTurn] =
    useState<ChatTurn | null>(null);

  const createdId = useRef<string | null>(
    conversationId
  );

  const {
    data: messages = [],
    isPending: messagesPending,
    isError: messagesError,
    refetch,
  } = useConversationMessages(conversationId);

  const savedTurns = restoreTurns(
    messages,
    conversationId
  );

  const turns = pendingTurn
    ? [...savedTurns, pendingTurn]
    : savedTurns;

  const mutation = useMutation({
    mutationFn: async (value: string) => {
      const token = await getAccessToken();

      let activeId = createdId.current;

      if (!activeId) {
        const conversation =
          await api.createConversation(
            {
              title: value.slice(0, 100),
            },
            token
          );

        activeId = conversation.id;
        createdId.current = activeId;
      }

      const result = await api.executeQuery(
        {
          question: value,
          max_retries: 2,
          conversation_id: activeId,
        },
        token
      );

      return {
        result,
        conversationId: activeId,
      };
    },

    onSuccess: async ({
      result,
      conversationId: activeId,
    }) => {
      setPendingTurn((previous) =>
        previous
          ? { ...previous, result }
          : previous
      );

      const messagesKey =
        conversationKeys.messages(activeId);

      try {
        await queryClient.fetchQuery({
          queryKey: messagesKey,

          queryFn: async () => {
            const token = await getAccessToken();

            return api.getMessages(
              activeId,
              token
            );
          },

          staleTime: 0,
        });

        await queryClient.invalidateQueries({
          queryKey: conversationKeys.all,
          exact: true,
        });

        setPendingTurn(null);

        if (!conversationId) {
          router.replace(
            `/ask?conversation_id=${encodeURIComponent(activeId)}`
          );
        }
      } catch {
        // The query succeeded, but refreshing history failed.
        // Keep the result visible rather than submitting again.
        await queryClient.invalidateQueries({
          queryKey: conversationKeys.all,
          exact: true,
        });
      }
    },

    onError: (error) => {
      setPendingTurn((previous) =>
        previous
          ? {
              ...previous,
              error: error.message,
            }
          : previous
      );

      void queryClient.invalidateQueries({
        queryKey: conversationKeys.all,
        exact: true,
      });
    },
  });

  const loadingHistory =
    Boolean(conversationId) && messagesPending;

  const historyUnavailable =
    Boolean(conversationId) && messagesError;

  const historyRefreshRequired =
    Boolean(pendingTurn?.result) &&
    !mutation.isPending;

  const inputDisabled =
    mutation.isPending ||
    loadingHistory ||
    historyUnavailable ||
    historyRefreshRequired;

  function handleSubmit() {
    const value = question.trim();

    if (!value || inputDisabled) {
      return;
    }

    setPendingTurn({
      id: crypto.randomUUID(),
      question: value,
    });

    setQuestion("");

    mutation.mutate(value);
  }

  return (
    <div className="flex min-h-full flex-col">

      <div className="mx-auto flex w-full max-w-4xl flex-1 flex-col justify-center px-6 py-10">

        {loadingHistory ? (
          <div className="flex items-center justify-center gap-2 text-sm text-muted-foreground">
            <Loader2 className="size-4 animate-spin" />
            Loading conversation...
          </div>
        ) : historyUnavailable ? (
          <div className="space-y-3 text-center">
            <p className="text-sm text-destructive">
              Could not load this conversation.
            </p>

            <Button
              variant="outline"
              onClick={() => refetch()}
            >
              Retry
            </Button>
          </div>
        ) : turns.length === 0 ? (
          <div className="space-y-8">

            <div className="space-y-4 text-center">

              <div className="mx-auto flex size-14 items-center justify-center rounded-2xl bg-brand-purple text-brand-periwinkle">
                <Sparkles size={28} />
              </div>

              <h1 className="text-3xl font-semibold tracking-tight md:text-4xl">
                Ask your database.
              </h1>

              <p className="text-muted-foreground">
                Explore your data using natural language.
              </p>

            </div>

            <div className="grid gap-3 md:grid-cols-3">
              {suggestions.map((item) => (
                <button
                  key={item.title}
                  type="button"
                  onClick={() =>
                    setQuestion(item.question)
                  }
                  className="rounded-xl border border-border bg-card p-4 text-left transition-colors hover:border-brand-royal hover:bg-accent"
                >
                  <item.icon
                    size={20}
                    className="mb-3 text-primary"
                  />

                  <p className="text-sm font-medium">
                    {item.title}
                  </p>

                  <p className="mt-2 text-xs leading-relaxed text-muted-foreground">
                    {item.question}
                  </p>
                </button>
              ))}
            </div>

          </div>
        ) : (
          <div className="space-y-8">

            {turns.map((turn) => (
              <div
                key={turn.id}
                className="space-y-4"
              >
                <div className="ml-auto w-fit max-w-[85%] rounded-xl bg-accent px-4 py-3 text-sm">
                  {turn.question}
                </div>

                <div className="flex items-start gap-3">

                  <Sparkles
                    size={20}
                    className="mt-1 shrink-0 text-primary"
                  />

                  <div className="min-w-0 flex-1 space-y-4">

                    <p className="text-sm font-medium">
                      SQLAgent
                    </p>

                    {turn.result ? (
                      <QueryResult
                        result={turn.result}
                      />
                    ) : turn.error ? (
                      <p
                        role="alert"
                        className="text-sm text-destructive"
                      >
                        {turn.error}
                      </p>
                    ) : (
                      <div className="flex items-center gap-2 text-sm text-muted-foreground">
                        <Loader2 className="size-4 animate-spin" />
                        Processing your query...
                      </div>
                    )}

                  </div>
                </div>
              </div>
            ))}

            {historyRefreshRequired && (
              <div className="space-y-2">
                <p className="text-sm text-destructive">
                  The query finished, but conversation
                  history could not be refreshed.
                </p>

                <Button
                  variant="outline"
                  onClick={() => {
                    const id = createdId.current;

                    if (id) {
                      window.location.assign(
                        `/ask?conversation_id=${encodeURIComponent(id)}`
                      );
                    }
                  }}
                >
                  Reload conversation
                </Button>
              </div>
            )}

          </div>
        )}

      </div>

      <div className="sticky bottom-0 bg-background px-6 pb-6 pt-3">

        <div className="mx-auto max-w-4xl">

          <form
            onSubmit={(event) => {
              event.preventDefault();
              handleSubmit();
            }}
            className="flex items-end gap-3 rounded-xl border border-brand-royal bg-card p-3"
          >

            <Textarea
              value={question}
              disabled={inputDisabled}
              onChange={(event) =>
                setQuestion(event.target.value)
              }
              onKeyDown={(event) => {
                if (
                  event.key === "Enter" &&
                  !event.shiftKey &&
                  !event.nativeEvent.isComposing
                ) {
                  event.preventDefault();
                  handleSubmit();
                }
              }}
              maxLength={4000}
              placeholder="Ask your database anything..."
              className="min-h-14 resize-none border-0 bg-transparent shadow-none focus-visible:ring-0 dark:bg-transparent"
            />

            <Button
              type="submit"
              size="icon"
              disabled={
                !question.trim() || inputDisabled
              }
              aria-label="Send query"
            >
              {mutation.isPending ? (
                <Loader2 className="size-5 animate-spin" />
              ) : (
                <ArrowUp size={20} />
              )}
            </Button>

          </form>

          <p className="mt-3 text-center text-xs text-muted-foreground">
            PostgreSQL · Read-only queries
          </p>

        </div>
      </div>

    </div>
  );
}

function AskWorkspace() {
  const searchParams = useSearchParams();

  const conversationId =
    searchParams.get("conversation_id");

  return (
    <ConversationChat
      key={conversationId ?? "new-conversation"}
      conversationId={conversationId}
    />
  );
}

export default function AskPage() {
  return (
    <Suspense
      fallback={
        <div className="flex min-h-full items-center justify-center text-sm text-muted-foreground">
          Loading workspace...
        </div>
      }
    >
      <AskWorkspace />
    </Suspense>
  );
}
