
"use client";

import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";
import { getAccessToken } from "@/lib/auth/token";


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
