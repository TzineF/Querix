
"use client";

import {
  useQuery,
  useMutation,
  useQueryClient,
} from "@tanstack/react-query";

import { api } from "@/lib/api";
import { getAccessToken } from "@/lib/auth/token";

import type { SavedQueryCreate } from "@/types/api";


export function useSavedQueries(userId: string) {

  return useQuery({
    queryKey: ["saved-queries", userId],

    queryFn: async () => {
      const token = await getAccessToken();
      return api.listSavedQueries(token);
    },

    enabled: Boolean(userId),
    retry: false,
  });
}


export function useCreateSavedQuery(userId: string) {

  const client = useQueryClient();

  return useMutation({

    mutationFn: async (request: SavedQueryCreate) => {
      const token = await getAccessToken();
      return api.createSavedQuery(request, token);
    },

    onSuccess: async () => {
      await Promise.all([
        client.invalidateQueries({
          queryKey: ["saved-queries", userId],
        }),
        client.invalidateQueries({
          queryKey: ["audit-logs", userId],
        }),
      ]);
    },
  });
}


export function useDeleteSavedQuery(userId: string) {

  const client = useQueryClient();

  return useMutation({

    mutationFn: async (id: string) => {
      const token = await getAccessToken();
      return api.deleteSavedQuery(id, token);
    },

    onSuccess: async () => {
      await Promise.all([
        client.invalidateQueries({
          queryKey: ["saved-queries", userId],
        }),
        client.invalidateQueries({
          queryKey: ["audit-logs", userId],
        }),
      ]);
    },
  });
}


export function useAuditLogs(
  userId: string,
  offset = 0
) {

  return useQuery({
    queryKey: ["audit-logs", userId, offset],

    queryFn: async () => {
      const token = await getAccessToken();
      return api.getAuditLogs(token, 50, offset);
    },

    enabled: Boolean(userId),
    retry: false,
    staleTime: 0,
  });
}
