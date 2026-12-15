
"use client";

import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";
import { getAccessToken } from "@/lib/auth/token";

export const conversationKeys = {
  all: ["conversations"] as const,

  messages: (conversationId: string) =>
    ["conversations", conversationId, "messages"] as const,
};

export function useConversations() {
  return useQuery({
    queryKey: conversationKeys.all,

    queryFn: async () => {
      const token = await getAccessToken();

      return api.listConversations(token);
    },

    staleTime: 30_000,
    retry: false,
  });
}

export function useConversationMessages(
  conversationId: string | null
) {
  return useQuery({
    queryKey: conversationKeys.messages(
      conversationId ?? ""
    ),

    queryFn: async () => {
      if (!conversationId) {
        throw new Error("Conversation ID is required.");
      }

      const token = await getAccessToken();

      return api.getMessages(
        conversationId,
        token
      );
    },

    enabled: Boolean(conversationId),
    staleTime: 30_000,
    retry: false,
  });
}
