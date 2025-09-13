export const UsageType = {
  WEBAPP: "webapp",
  API: "api"
} as const;

export type UsageType = typeof UsageType[keyof typeof UsageType]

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