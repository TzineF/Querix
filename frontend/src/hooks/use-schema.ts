
"use client";

import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";
import { getAccessToken } from "@/lib/auth/token";

export const schemaKeys = {
  all: ["database-schema"] as const,
};

export function useSchema() {
  return useQuery({
    queryKey: schemaKeys.all,

    queryFn: async () => {
      const token = await getAccessToken();

      return api.getSchema(token);
    },

    staleTime: 60_000,
    retry: false,
    refetchOnWindowFocus: false,
  });
}
