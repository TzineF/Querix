
export interface QueryRequest {
  question: string;
  max_retries?: number;
  conversation_id?: string | null;
}

export interface ExecutionResult {
  sql: string;
  columns: string[];
  rows: (unknown[] | Record<string, unknown>)[];
  row_count: number;
  execution_ms: number;
}

export interface QueryResponse {
  question: string;
  status: "completed" | "failed";
  sql: string | null;
  explanation: string | null;
  provider: string | null;
  model: string | null;
  retry_count: number;
  execution: ExecutionResult | null;
  error: string | null;
  conversation_id: string | null;
}

export interface ConversationCreate {
  title: string;
}

export interface Conversation {
  id: string;
  title: string;
  created_at: string;
}

export interface Message {
  id: string;
  role: string;
  content: string;
  created_at: string;
}

export interface AuthenticatedUser {
  id: string;
  authenticated: boolean;
}

export interface JobRequest {
  question: string;
  max_retries?: number;
  delay_seconds?: number;
}

export interface JobResponse {
  job_id: string;
  status: string;
}

export interface JobStatusResponse {
  job_id: string;
  status:
    | "PENDING"
    | "STARTED"
    | "SUCCESS"
    | "FAILURE"
    | "RETRY"
    | "REVOKED";
  result: QueryResponse | null;
  error: string | null;
}

// Database schema models

export interface SchemaColumn {
  name: string;
  type: string;
  nullable: boolean;
  primary_key: boolean;
  sample_values: string[];
}

export interface SchemaForeignKey {
  columns: string[];
  ref_table: string;
  ref_columns: string[];
}

export interface SchemaIndex {
  name: string;
  columns: string[];
  unique: boolean;
}

export interface SchemaTable {
  schema_name: string | null;
  name: string;
  kind: "table" | "view";
  row_count: number | null;
  columns: SchemaColumn[];
  foreign_keys: SchemaForeignKey[];
  indexes: SchemaIndex[];
}

export interface SchemaResponse {
  schema: string;
  tables: SchemaTable[];
}



export interface HistoryItem {
  id: string;
  conversation_id: string;
  question: string;
  sql: string | null;
  status: string;
  created_at: string;
}

export interface HistoryResponse {
  items: HistoryItem[];
  total: number;
  limit: number;
  offset: number;
}

export interface HistoryFilters {
  search?: string;
  query_status?: "completed" | "failed";
  limit?: number;
  offset?: number;
}

export interface DashboardResponse {
  total_queries: number;
  successful_queries: number;
  failed_queries: number;
  total_conversations: number;
  success_rate: number;
  recent_queries: HistoryItem[];
}


export interface ConnectionInfo {
  source: "demo" | "user";
  host: string | null;
  port: number | null;
  database: string;
  username: string | null;
}

export interface ConnectionSave {
  host: string;
  port: number;
  database: string;
  username: string;
  password: string;
}

export interface ConnectionStatus {
  status: "connected" | "disconnected";
  database: string;
  database_type: string;
  read_only: boolean | null;
  latency_ms: number | null;
  ssl_mode: string;
  error: string | null;
}

export interface ApplicationSettings {
  provider: string;
  model: string;
  temperature: number;
  llm_timeout: number;
  database_timeout: number;
  max_rows: number;
}



export interface SavedQueryCreate {
  title: string;
  question: string;
}

export interface SavedQuery {
  id: string;
  title: string;
  question: string;
  created_at: string;
}

export interface AuditLog {
  id: string;
  action: string;
  details: Record<string, unknown> | null;
  created_at: string;
}
