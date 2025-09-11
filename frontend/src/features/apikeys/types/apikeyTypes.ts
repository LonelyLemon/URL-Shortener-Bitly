export interface APIKeyBase {
  id: string;
  is_active: boolean;
  usage_count: number;
  monthly_limit_usd: number | null;
  created_at: string;
  updated_at: string | null;
}

export interface APIKeyCreateResponse {
  id: string;
  api_key: string;
}

export interface APIKeyListResponse extends APIKeyBase {}

export interface APIKeyDeleteResponse {
  id: string;
  message: string;
}

export interface APIKeyStatusResponse {
  id: string;
  message: string;
}

export interface ChatRequestPayload {
  prompt: string;
}

export interface ChatCompletionResponse {
  response: string;
  usage: {
    prompt_tokens: number;
    completion_tokens: number;
    total_tokens: number;
    cost: number;
  };
}