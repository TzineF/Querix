
"use client";

import {
  useMutation,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";

import { api } from "@/lib/api";
import { getAccessToken } from "@/lib/auth/token";
import { schemaKeys } from "@/hooks/use-schema";

import type { ConnectionSave } from "@/types/api";


export function useConnection(userId: string) {
  return useQuery({
    queryKey: ["connection", userId],

    queryFn: async () => {
      const token = await getAccessToken();
      return api.getConnection(token);
    },

    enabled: Boolean(userId),
  });
}


function useRefreshConnection(userId: string) {
  const client = useQueryClient();

  return async () => {
    // Drop the old database's schema instead of showing it while refetching.
    client.removeQueries({ queryKey: schemaKeys.all });

    await Promise.all([
      client.invalidateQueries({
        queryKey: ["connection", userId],
      }),
      client.invalidateQueries({
        queryKey: ["connection-status", userId],
      }),
      client.invalidateQueries({
        queryKey: ["audit-logs", userId],
      }),
    ]);
  };
}


export function useSaveConnection(userId: string) {
  return useMutation({
    mutationFn: async (request: ConnectionSave) => {
      const token = await getAccessToken();
      return api.saveConnection(request, token);
    },

    onSuccess: useRefreshConnection(userId),
  });
}


export function useDeleteConnection(userId: string) {
  return useMutation({
    mutationFn: async () => {
      const token = await getAccessToken();
      return api.deleteConnection(token);
    },

    onSuccess: useRefreshConnection(userId),
  });
}


export function useConnectionStatus(userId: string) {
  return useQuery({
    queryKey: ["connection-status", userId],

    queryFn: async () => {
      const token = await getAccessToken();
      return api.getConnectionStatus(token);
    },

    enabled: Boolean(userId),
    staleTime: 30000,
    retry: false,
    refetchOnWindowFocus: false,
  });
}


export function useApplicationSettings(userId: string) {
  return useQuery({
    queryKey: ["application-settings", userId],

    queryFn: async () => {
      const token = await getAccessToken();
      return api.getSettings(token);
    },

    enabled: Boolean(userId),
    staleTime: 60000,
    retry: false,
  });
}
