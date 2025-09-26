import React, {
  createContext,
  useState,
  useEffect,
  useContext,
  useCallback,
} from 'react';

import type { ReactNode } from 'react';


import type {
  UsageSummaryResponse,
  UsageLogItem,
  UsageHistoryParams,
  UsageType,
  UsageBreakdown
} from '../types/usageTypes';

import {
  getUsageSummary,
  getUsageHistory,
  getWebappUsageSummary,
  getAPIUsageSummary,
} from '../api/usageAPI';

import { useAuth } from '../../auth/hooks/useAuth';

interface UsageContextType {
  // Summary data
  totalSummary: UsageSummaryResponse | null;
  webappSummary: UsageSummaryResponse | null;
  apiSummary: UsageSummaryResponse | null;
  
  // History data
  usageHistory: UsageLogItem[];
  totalHistoryCount: number;
  
  // Loading states
  summaryLoading: boolean;
  historyLoading: boolean;
  error: string | null;
  
  // Current filters
  currentFilter: UsageType | null;
  currentPage: number;
  itemsPerPage: number;
  
  // Actions
  fetchSummaries: () => Promise<void>;
  fetchHistory: (params?: UsageHistoryParams) => Promise<void>;
  loadMoreHistory: () => Promise<void>;
  setFilter: (filter: UsageType | null) => void;
  refreshData: () => Promise<void>;
  clearError: () => void;
  
  // Computed data
  getUsageBreakdown: () => UsageBreakdown[];
  getTotalCost: () => number;
  getTotalTokens: () => number;
}

const UsageContext = createContext<UsageContextType | undefined>(undefined);

// eslint-disable-next-line react-refresh/only-export-components
export const useUsage = () => {
  const context = useContext(UsageContext);
  if (context === undefined) {
    throw new Error('useUsage must be used within a UsageProvider');
  }
  return context;
};

export const UsageProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const { user, accessToken, logout } = useAuth();
  const isAuthenticated = !!user && !!accessToken;

  // State
  const [totalSummary, setTotalSummary] = useState<UsageSummaryResponse | null>(null);
  const [webappSummary, setWebappSummary] = useState<UsageSummaryResponse | null>(null);
  const [apiSummary, setAPISummary] = useState<UsageSummaryResponse | null>(null);
  
  const [usageHistory, setUsageHistory] = useState<UsageLogItem[]>([]);
  const [totalHistoryCount, setTotalHistoryCount] = useState<number>(0);
  
  const [summaryLoading, setSummaryLoading] = useState<boolean>(false);
  const [historyLoading, setHistoryLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  
  const [currentFilter, setCurrentFilter] = useState<UsageType | null>(null);
  const [currentPage, setCurrentPage] = useState<number>(0);
  const itemsPerPage = 20;

  // Error handler
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const handleApiError = useCallback((err: any) => {
    console.error("API Error in UsageProvider:", err);
    let errorMessage = err.message || 'An unknown error occurred.';
    
    if (errorMessage.includes('Authentication') || errorMessage.includes('401') || errorMessage.includes('403')) {
      errorMessage = 'Session expired. Please log in again.';
      logout();
    }
    
    setError(errorMessage);
  }, [logout]);

  // Actions
  const clearError = useCallback(() => {
    setError(null);
  }, []);

  const fetchSummaries = useCallback(async () => {
    if (!isAuthenticated) return;
    
    setSummaryLoading(true);
    setError(null);
    
    try {
      const [total, webapp, api] = await Promise.all([
        getUsageSummary(),
        getWebappUsageSummary(),
        getAPIUsageSummary()
      ]);
      
      setTotalSummary(total);
      setWebappSummary(webapp);
      setAPISummary(api);
    } catch (err) {
      handleApiError(err);
    } finally {
      setSummaryLoading(false);
    }
  }, [isAuthenticated, handleApiError]);

  const fetchHistory = useCallback(async (params?: UsageHistoryParams) => {
    if (!isAuthenticated) return;
    
    setHistoryLoading(true);
    setError(null);
    
    try {
      const historyParams = {
        ...params,
        usage_type: currentFilter || params?.usage_type,
        limit: itemsPerPage,
        offset: (params?.offset !== undefined) ? params.offset : 0,
      };
      
      const result = await getUsageHistory(historyParams);
      
      if (historyParams.offset === 0) {
        setUsageHistory(result.items);
      } else {
        setUsageHistory(prev => [...prev, ...result.items]);
      }
      
      setTotalHistoryCount(result.total);
    } catch (err) {
      handleApiError(err);
    } finally {
      setHistoryLoading(false);
    }
  }, [isAuthenticated, handleApiError, currentFilter, itemsPerPage]);

  const loadMoreHistory = useCallback(async () => {
    const nextOffset = (currentPage + 1) * itemsPerPage;
    await fetchHistory({ offset: nextOffset });
    setCurrentPage(prev => prev + 1);
  }, [currentPage, itemsPerPage, fetchHistory]);

  const setFilter = useCallback((filter: UsageType | null) => {
    setCurrentFilter(filter);
    setCurrentPage(0);
    setUsageHistory([]);
  }, []);

  const refreshData = useCallback(async () => {
    await Promise.all([
      fetchSummaries(),
      fetchHistory({ offset: 0 })
    ]);
    setCurrentPage(0);
  }, [fetchSummaries, fetchHistory]);

  // Computed values
  const getUsageBreakdown = useCallback((): UsageBreakdown[] => {
    if (!webappSummary || !apiSummary) return [];
    
    const webappCost = webappSummary.cost;
    const apiCost = apiSummary.cost;
    const totalCost = webappCost + apiCost;
    
    const webappTokens = webappSummary.total_tokens;
    const apiTokens = apiSummary.total_tokens;
    
    if (totalCost === 0) return [];
    
    return [
      {
        usage_type: "webapp",
        cost: webappCost,
        tokens: webappTokens,
        requests: usageHistory.filter(item => item.usage_type === "webapp").length,
        percentage: (webappCost / totalCost) * 100
      },
      {
        usage_type: "api",
        cost: apiCost,
        tokens: apiTokens,
        requests: usageHistory.filter(item => item.usage_type === "api").length,
        percentage: (apiCost / totalCost) * 100
      }
    ];
  }, [webappSummary, apiSummary, usageHistory]);

  const getTotalCost = useCallback((): number => {
    return totalSummary?.cost || 0;
  }, [totalSummary]);

  const getTotalTokens = useCallback((): number => {
    return totalSummary?.total_tokens || 0;
  }, [totalSummary]);

  // Effects
  useEffect(() => {
    if (isAuthenticated) {
      fetchSummaries();
    }
  }, [isAuthenticated, fetchSummaries]);

  useEffect(() => {
    if (isAuthenticated) {
      fetchHistory({ offset: 0 });
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isAuthenticated, currentFilter]);

  const contextValue: UsageContextType = {
    totalSummary,
    webappSummary,
    apiSummary,
    usageHistory,
    totalHistoryCount,
    summaryLoading,
    historyLoading,
    error,
    currentFilter,
    currentPage,
    itemsPerPage,
    
    fetchSummaries,
    fetchHistory,
    loadMoreHistory,
    setFilter,
    refreshData,
    clearError,
    
    getUsageBreakdown,
    getTotalCost,
    getTotalTokens,
  };

  if (!isAuthenticated && user === undefined) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-100 text-gray-800">
        <p className="text-lg">Checking authentication...</p>
      </div>
    );
  }

  return (
    <UsageContext.Provider value={contextValue}>
      {children}
    </UsageContext.Provider>
  );
};