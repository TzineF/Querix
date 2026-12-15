
"use client";

import {
  Zap,
  Clock,
  CheckCircle2,
  XCircle,
  Loader2,
} from "lucide-react";

import { authClient } from "@/lib/auth/client";

import {
  useTrackedJobs,
  useJobStatuses,
  useSubmitJob,
  useRemoveJob,
} from "@/hooks/use-jobs";

import {
  JobForm,
} from "@/components/jobs/job-form";

import {
  JobCard,
} from "@/components/jobs/job-card";

function JobsWorkspace({
  userId,
}: {
  userId: string;
}) {
  const {
    data: jobs = [],
    isPending: jobsPending,
  } = useTrackedJobs(userId);

  const statuses = useJobStatuses(
    userId,
    jobs
  );

  const submitJob = useSubmitJob(userId);

  const removeJob = useRemoveJob(userId);

  const entries = jobs.map(
    (job, index) => ({
      job,
      query: statuses[index],
      data: statuses[index]?.data,
    })
  );

  const activeCount = entries.filter(
    ({ data, query }) =>
      !query?.isError &&
      data &&
      ["PENDING", "STARTED", "RETRY"].includes(
        data.status
      )
  ).length;

  const completedCount = entries.filter(
    ({ data }) =>
      data?.status === "SUCCESS" &&
      data.result?.status === "completed"
  ).length;

  const failedCount = entries.filter(
    ({ data }) =>
      data?.status === "FAILURE" ||
      (
        data?.status === "SUCCESS" &&
        data.result?.status === "failed"
      )
  ).length;

  const statistics = [
    {
      label: "Total jobs",
      value: jobs.length,
      icon: Zap,
      color: "text-primary",
    },
    {
      label: "Active",
      value: activeCount,
      icon: Clock,
      color: "text-primary",
    },
    {
      label: "Completed",
      value: completedCount,
      icon: CheckCircle2,
      color: "text-success",
    },
    {
      label: "Failed",
      value: failedCount,
      icon: XCircle,
      color: "text-destructive",
    },
  ];

  return (
    <div className="mx-auto w-full max-w-6xl space-y-6 p-6 md:p-8">

      <div className="space-y-2">

        <h1 className="text-2xl font-semibold tracking-tight md:text-3xl">
          Background jobs
        </h1>

        <p className="text-sm text-muted-foreground">
          Submit, monitor and retrieve
          asynchronous database queries.
        </p>

      </div>

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">

        {statistics.map((item) => (
          <div
            key={item.label}
            className="rounded-xl border border-border bg-card p-4"
          >

            <div className="flex items-center justify-between gap-2">

              <p className="text-sm text-muted-foreground">
                {item.label}
              </p>

              <item.icon
                className={`size-4 ${item.color}`}
              />

            </div>

            <p className="mt-3 text-2xl font-semibold">
              {item.value}
            </p>

          </div>
        ))}

      </div>

      <JobForm
        isPending={
          submitJob.isPending ||
          jobsPending
        }
        error={
          submitJob.error?.message
        }
        onSubmit={async (request) => {
          await submitJob.mutateAsync(
            request
          );
        }}
      />

      <section className="space-y-4">

        <div className="flex items-center justify-between">

          <h2 className="text-lg font-semibold">
            Recent jobs
          </h2>

          <span className="text-xs text-muted-foreground">
            {jobs.length} tracked
          </span>

        </div>

        {jobsPending ? (
          <div className="flex items-center justify-center gap-2 rounded-xl border border-border p-10 text-sm text-muted-foreground">

            <Loader2 className="size-4 animate-spin" />

            Loading jobs...

          </div>
        ) : jobs.length === 0 ? (
          <div className="flex flex-col items-center justify-center gap-3 rounded-xl border border-border bg-card p-12">

            <Zap className="size-8 text-muted-foreground" />

            <p className="font-medium">
              No background jobs yet
            </p>

            <p className="text-center text-sm text-muted-foreground">
              Submit your first background
              query using the form above.
            </p>

          </div>
        ) : (
          entries.map(({ job, query, data }) => (
            <JobCard
              key={job.id}
              job={job}
              data={data}
              isFetching={
                query?.isFetching ?? false
              }
              error={query?.error?.message}
              onRefresh={() => {
                void query?.refetch();
              }}
              onRemove={() =>
                removeJob(job.id)
              }
            />
          ))
        )}

      </section>

      <p className="text-center text-xs text-muted-foreground">
        Powered by Celery and Redis ·
        Job history is stored in this browser.
      </p>

    </div>
  );
}

export default function JobsPage() {
  const {
    data: session,
    isPending,
  } = authClient.useSession();

  if (isPending) {
    return (
      <div className="flex min-h-80 items-center justify-center gap-2 text-sm text-muted-foreground">

        <Loader2 className="size-4 animate-spin" />

        Loading workspace...

      </div>
    );
  }

  if (!session?.user?.id) {
    return (
      <div className="p-8 text-sm text-destructive">
        Please sign in to access background jobs.
      </div>
    );
  }

  return (
    <JobsWorkspace
      key={session.user.id}
      userId={session.user.id}
    />
  );
}
