
"use client";

import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";
import { getAccessToken } from "@/lib/auth/token";

import type { HistoryFilters } from "@/types/api";


export function useHistory(
  userId: string,
  filters: HistoryFilters
) {
  return useQuery({
    queryKey: ["history", userId, filters],

    queryFn: async () => {
      const token = await getAccessToken();

      return api.getHistory(filters, token);
    },

    enabled: Boolean(userId),
    staleTime: 0,
    retry: false,
  });
}


export function useDashboard(userId: string) {
  return useQuery({
    queryKey: ["dashboard", userId],

    queryFn: async () => {
      const token = await getAccessToken();

      return api.getDashboard(token);
    },

    enabled: Boolean(userId),
    staleTime: 0,
    retry: false,
  });
}
