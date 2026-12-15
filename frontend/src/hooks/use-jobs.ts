
"use client";

import {
  useMutation,
  useQueries,
  useQuery,
  useQueryClient,
  queryOptions,
} from "@tanstack/react-query";

import { api, ApiError } from "@/lib/api";
import { getAccessToken } from "@/lib/auth/token";

import {
  loadJobs,
  saveJobs,
  type TrackedJob,
} from "@/lib/job-storage";

import type {
  JobRequest,
  JobStatusResponse,
} from "@/types/api";


export const jobKeys = {
  list: (userId: string) =>
    ["jobs", userId, "list"] as const,

  status: (userId: string, jobId: string) =>
    ["jobs", userId, "status", jobId] as const,
};


export function isTerminalStatus(
  status: JobStatusResponse["status"] | undefined
) {
  return (
    status === "SUCCESS" ||
    status === "FAILURE" ||
    status === "REVOKED"
  );
}


export function useTrackedJobs(userId: string) {
  return useQuery({
    queryKey: jobKeys.list(userId),

    queryFn: () => loadJobs(userId),

    staleTime: Infinity,

    retry: false,

    refetchOnWindowFocus: false,
  });
}


export function useJobStatuses(
  userId: string,
  jobs: TrackedJob[]
) {
  return useQueries({
    queries: jobs.map((job) =>
      queryOptions({
        queryKey: jobKeys.status(
          userId,
          job.id
        ),

        queryFn: async (): Promise<JobStatusResponse> => {
          const token = await getAccessToken();

          return api.getJobStatus(
            job.id,
            token
          );
        },

        retry: false,

        staleTime: Infinity,

        refetchOnWindowFocus: false,

        refetchInterval: (query) => {
          const status =
            query.state.data?.status;

          const error = query.state.error;

          if (isTerminalStatus(status)) {
            return false;
          }

          if (
            error instanceof ApiError &&
            [401, 403, 404].includes(error.status)
          ) {
            return false;
          }

          return error ? 5000 : 2000;
        },
      })
    ),
  });
}


export function useSubmitJob(userId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (
      request: JobRequest
    ) => {
      const token = await getAccessToken();

      const response = await api.submitJob(
        request,
        token
      );

      return {
        id: response.job_id,
        question: request.question,
        created_at: new Date().toISOString(),
        delay_seconds:
          request.delay_seconds ?? 0,
      } satisfies TrackedJob;
    },

    onSuccess: (job) => {
      const key = jobKeys.list(userId);

      const previous =
        queryClient.getQueryData<TrackedJob[]>(
          key
        ) ?? loadJobs(userId);

      const updated = [
        job,
        ...previous.filter(
          (item) => item.id !== job.id
        ),
      ];

      queryClient.setQueryData(
        key,
        updated
      );

      try {
        saveJobs(userId, updated);
      } catch {
        console.warn(
          "Unable to persist background jobs."
        );
      }
    },
  });
}


export function useRemoveJob(userId: string) {
  const queryClient = useQueryClient();

  return (jobId: string) => {
    const key = jobKeys.list(userId);

    const previous =
      queryClient.getQueryData<TrackedJob[]>(
        key
      ) ?? [];

    const updated = previous.filter(
      (job) => job.id !== jobId
    );

    saveJobs(userId, updated);

    queryClient.setQueryData(
      key,
      updated
    );

    queryClient.removeQueries({
      queryKey: jobKeys.status(
        userId,
        jobId
      ),
      exact: true,
    });
  };
}
