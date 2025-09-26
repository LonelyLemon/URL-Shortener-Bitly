import type {
  UsageSummaryResponse,
  UsageLogListResponse,
  UsageSummaryParams,
  UsageHistoryParams,
  UsageType,
  UsageGroupedSummaryResponse,
  UsageTimeseriesPoint,
  UsageFeature,
} from '../types/usageTypes';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "/api";
const USAGE_PATH = "/usage";

const getAuthToken = (): string | null => {
  return localStorage.getItem('access_token');
};

const getHeaders = () => {
  const token = getAuthToken();
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
  };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  return headers;
};

// === USAGE SUMMARY ===

export const getUsageSummary = async (params?: UsageSummaryParams): Promise<UsageSummaryResponse> => {
  const searchParams = new URLSearchParams();
  
  if (params?.usage_type) {
    searchParams.append('usage_type', params.usage_type);
  }

  const url = `${API_BASE_URL}${USAGE_PATH}/summary${
    searchParams.toString() ? `?${searchParams.toString()}` : ''
  }`;

  const response = await fetch(url, {
    headers: getHeaders(),
  });

  if (!response.ok) {
    throw new Error(`Failed to fetch usage summary: ${response.statusText}`);
  }

  return response.json();
};

// === USAGE HISTORY ===

export const getUsageHistory = async (params?: UsageHistoryParams): Promise<UsageLogListResponse> => {
  const searchParams = new URLSearchParams();
  
  if (params?.usage_type) {
    searchParams.append('usage_type', params.usage_type);
  }
  if (params?.limit) {
    searchParams.append('limit', params.limit.toString());
  }
  if (params?.offset) {
    searchParams.append('offset', params.offset.toString());
  }

  const url = `${API_BASE_URL}${USAGE_PATH}/history${
    searchParams.toString() ? `?${searchParams.toString()}` : ''
  }`;

  const response = await fetch(url, {
    headers: getHeaders(),
  });

  if (!response.ok) {
    throw new Error(`Failed to fetch usage history: ${response.statusText}`);
  }

  return response.json();
};

// === CONVENIENCE FUNCTIONS ===

export const getWebappUsageSummary = async (): Promise<UsageSummaryResponse> => {
  return getUsageSummary({ usage_type: "webapp" });
};

export const getAPIUsageSummary = async (): Promise<UsageSummaryResponse> => {
  return getUsageSummary({ usage_type: "api" });
};

export const getWebappUsageHistory = async (limit?: number, offset?: number): Promise<UsageLogListResponse> => {
  return getUsageHistory({
    usage_type: "webapp",
    limit,
    offset
  });
};

export const getAPIUsageHistory = async (limit?: number, offset?: number): Promise<UsageLogListResponse> => {
  return getUsageHistory({
    usage_type: 'api',
    limit,
    offset
  });
};

export const getGroupedSummaryByFeature = async (
  params?: { 
    usage_type?: UsageType; 
    start?: string; 
    end?: string 
  }
): Promise<UsageGroupedSummaryResponse> => {
  const sp = new URLSearchParams();
  if (params?.usage_type) sp.append("usage_type", params.usage_type);
  if (params?.start) sp.append("start", params.start);
  if (params?.end) sp.append("end", params.end);
  const url = `${API_BASE_URL}${USAGE_PATH}/summary/by-feature${sp.toString() ? `?${sp}` : ""}`;
  const res = await fetch(url, { headers: getHeaders() });
  if (!res.ok) throw new Error(`Failed to fetch grouped summary: ${res.statusText}`);
  return res.json();
};

export const getTimeseries = async (
  params: { 
    usage_feature: UsageFeature; 
    usage_type?: UsageType; 
    interval?: "day"|"month"; 
    start?: string; 
    end?: string 
  }
): Promise<UsageTimeseriesPoint[]> => {
  const sp = new URLSearchParams({ usage_feature: params.usage_feature });
  if (params.usage_type) sp.append("usage_type", params.usage_type);
  if (params.interval) sp.append("interval", params.interval);
  if (params.start) sp.append("start", params.start);
  if (params.end) sp.append("end", params.end);
  const url = `${API_BASE_URL}${USAGE_PATH}/timeseries?${sp.toString()}`;
  const res = await fetch(url, { headers: getHeaders() });
  if (!res.ok) throw new Error(`Failed to fetch timeseries: ${res.statusText}`);
  return res.json();
};
