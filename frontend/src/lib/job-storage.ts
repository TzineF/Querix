
export interface TrackedJob {
    id: string;
    question: string;
    created_at: string;
    delay_seconds: number;
  }
  
  function storageKey(userId: string) {
    return `sqlagent:jobs:${userId}`;
  }
  
  export function loadJobs(
    userId: string
  ): TrackedJob[] {
    try {
      const raw = localStorage.getItem(
        storageKey(userId)
      );
  
      if (!raw) return [];
  
      const parsed = JSON.parse(raw);
  
      if (!Array.isArray(parsed)) return [];
  
      return parsed.filter(
        (job): job is TrackedJob =>
          job !== null &&
          typeof job === "object" &&
          typeof job.id === "string" &&
          typeof job.question === "string" &&
          typeof job.created_at === "string" &&
          typeof job.delay_seconds === "number"
      );
    } catch {
      return [];
    }
  }
  
  export function saveJobs(
    userId: string,
    jobs: TrackedJob[]
  ) {
    localStorage.setItem(
      storageKey(userId),
      JSON.stringify(jobs)
    );
  }
  
  export function addJob(
    userId: string,
    job: TrackedJob
  ): TrackedJob[] {
    const jobs = [
      job,
      ...loadJobs(userId).filter(
        (existing) => existing.id !== job.id
      ),
    ];
  
    saveJobs(userId, jobs);
  
    return jobs;
  }
  
  export function removeJob(
    userId: string,
    jobId: string
  ): TrackedJob[] {
    const jobs = loadJobs(userId).filter(
      (job) => job.id !== jobId
    );
  
    saveJobs(userId, jobs);
  
    return jobs;
  }
  