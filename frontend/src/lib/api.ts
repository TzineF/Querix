
import type {
  QueryRequest,
  QueryResponse,
  AuthenticatedUser,
  Conversation,
  ConversationCreate,
  Message,
  JobRequest,
  JobResponse,
  JobStatusResponse,
  SchemaResponse,
  HistoryResponse,
  HistoryFilters,
  DashboardResponse,
  ConnectionStatus,
  ApplicationSettings,
  SavedQuery,
  SavedQueryCreate,
  AuditLog,
} from "@/types/api";


const API_URL =
  process.env.NEXT_PUBLIC_API_URL ??
  "http://127.0.0.1:8000";


export class ApiError extends Error {
  constructor(
    public status: number,
    message: string
  ) {
    super(message);
    this.name = "ApiError";
  }
}


async function apiRequest<T>(
  path: string,
  token: string,
  options: RequestInit = {}
): Promise<T> {

  const headers = new Headers(options.headers);

  headers.set("Content-Type", "application/json");

  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers,
    cache: "no-store",
  });

  if (!response.ok) {

    const error = await response.json().catch(() => null);

    throw new ApiError(
      response.status,
      typeof error?.detail === "string"
        ? error.detail
        : `Request failed (${response.status})`
    );
  }

  return response.json() as Promise<T>;
}


export const api = {

  getCurrentUser(token: string) {
    return apiRequest<AuthenticatedUser>(
      "/api/v1/auth/me", token
    );
  },

  executeQuery(request: QueryRequest, token: string) {
    return apiRequest<QueryResponse>(
      "/api/v1/query", token,
      {
        method: "POST",
        body: JSON.stringify(request),
      }
    );
  },

  createConversation(
    request: ConversationCreate,
    token: string
  ) {
    return apiRequest<Conversation>(
      "/api/v1/conversations", token,
      {
        method: "POST",
        body: JSON.stringify(request),
      }
    );
  },

  listConversations(token: string) {
    return apiRequest<Conversation[]>(
      "/api/v1/conversations", token
    );
  },

  getMessages(conversationId: string, token: string) {
    return apiRequest<Message[]>(
      `/api/v1/conversations/${encodeURIComponent(conversationId)}/messages`,
      token
    );
  },

  getSchema(token: string) {
    return apiRequest<SchemaResponse>(
      "/api/v1/schema", token
    );
  },

  submitJob(request: JobRequest, token: string) {
    return apiRequest<JobResponse>(
      "/api/v1/jobs", token,
      {
        method: "POST",
        body: JSON.stringify(request),
      }
    );
  },

  getJobStatus(jobId: string, token: string) {
    return apiRequest<JobStatusResponse>(
      `/api/v1/jobs/${encodeURIComponent(jobId)}`,
      token
    );
  },

  getHistory(filters: HistoryFilters, token: string) {

    const params = new URLSearchParams();

    if (filters.search) {
      params.set("search", filters.search);
    }

    if (filters.query_status) {
      params.set("query_status", filters.query_status);
    }

    params.set("limit", String(filters.limit ?? 20));
    params.set("offset", String(filters.offset ?? 0));

    return apiRequest<HistoryResponse>(
      `/api/v1/history?${params.toString()}`,
      token
    );
  },

  getDashboard(token: string) {
    return apiRequest<DashboardResponse>(
      "/api/v1/dashboard", token
    );
  },

  getConnectionStatus(token: string) {
    return apiRequest<ConnectionStatus>(
      "/api/v1/connections/status", token
    );
  },

  getSettings(token: string) {
    return apiRequest<ApplicationSettings>(
      "/api/v1/settings", token
    );
  },

  listSavedQueries(token: string) {
    return apiRequest<SavedQuery[]>(
      "/api/v1/saved-queries", token
    );
  },

  createSavedQuery(
    request: SavedQueryCreate,
    token: string
  ) {
    return apiRequest<SavedQuery>(
      "/api/v1/saved-queries", token,
      {
        method: "POST",
        body: JSON.stringify(request),
      }
    );
  },

  deleteSavedQuery(id: string, token: string) {
    return apiRequest<{ deleted: boolean }>(
      `/api/v1/saved-queries/${encodeURIComponent(id)}`,
      token,
      {
        method: "DELETE",
      }
    );
  },

  getAuditLogs(
    token: string,
    limit = 50,
    offset = 0
  ) {
    return apiRequest<AuditLog[]>(
      `/api/v1/audit-logs?limit=${limit}&offset=${offset}`,
      token
    );
  },
};
