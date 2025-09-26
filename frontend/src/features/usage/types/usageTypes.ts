export const UsageType = {
  WEBAPP: "webapp",
  API: "api"
} as const;

export const UsageFeature = {
  RESPONSES: "responses",
  FILES: "files"
} as const;

export type UsageType = typeof UsageType[keyof typeof UsageType]

export type UsageFeature = typeof UsageFeature[keyof typeof UsageFeature]

export interface UsageSummaryResponse {
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
  cost: number;
}

export interface UsageLogItem {
  id: string;
  user_id: string;
  api_key_id?: string | null;
  conversation_id?: string | null;
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
  cost: number;
  model?: string | null;
  usage_type: UsageType;
  usage_feature?: UsageFeature;
  created_at: string;
}

export interface UsageLogListResponse {
  items: UsageLogItem[];
  total: number;
}

// Request parameters
export interface UsageSummaryParams {
  usage_type?: UsageType;
}

export interface UsageHistoryParams {
  usage_type?: UsageType;
  limit?: number;
  offset?: number;
}

export interface UsageGroupItem {
  key: string;
  requests: number;
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
  cost: number;
}

export interface UsageGroupedSummaryResponse {
  items: UsageGroupItem[];
  total_requests: number;
  total_tokens: number;
  total_cost: number;
}

export interface UsageTimeseriesPoint {
  date: string; // YYYY-MM-DD
  requests: number;
  tokens: number;
  cost: number;
}

// Chart data interfaces
export interface UsageChartData {
  date: string;
  webapp_cost: number;
  api_cost: number;
  webapp_tokens: number;
  api_tokens: number;
}

export interface UsageBreakdown {
  usage_type: UsageType;
  cost: number;
  tokens: number;
  requests: number;
  percentage: number;
}