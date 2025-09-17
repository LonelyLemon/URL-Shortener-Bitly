import React from "react";
import { useUsage } from "./usageProvider";
import { UsageType } from "../types/usageTypes";
import type { UsageLogItem } from "../types/usageTypes";

const SummaryCard: React.FC<{
  title: string;
  cost: number;
  tokens: number;
  loading: boolean;
  color: string;
}> = ({ title, cost, tokens, loading, color }) => {
  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 4,
    }).format(amount);
  };

  const formatNumber = (num: number) => {
    return new Intl.NumberFormat('en-US').format(num);
  };

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow p-6 animate-pulse">
        <div className="h-4 bg-gray-200 rounded w-1/2 mb-4"></div>
        <div className="h-8 bg-gray-200 rounded w-3/4 mb-2"></div>
        <div className="h-4 bg-gray-200 rounded w-1/2"></div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-medium text-gray-500">{title}</h3>
        <div className={`w-3 h-3 rounded-full ${color}`}></div>
      </div>
      <div className="space-y-2">
        <div>
          <p className="text-2xl font-bold text-gray-900">{formatCurrency(cost)}</p>
          <p className="text-xs text-gray-500">Total Cost</p>
        </div>
        <div>
          <p className="text-lg font-semibold text-gray-700">{formatNumber(tokens)}</p>
          <p className="text-xs text-gray-500">Total Tokens</p>
        </div>
      </div>
    </div>
  );
};

const UsageBreakdownChart: React.FC<{
  webappCost: number;
  apiCost: number;
  loading: boolean;
}> = ({ webappCost, apiCost, loading }) => {
  const total = webappCost + apiCost;
  const webappPercentage = total > 0 ? (webappCost / total) * 100 : 0;
  const apiPercentage = total > 0 ? (apiCost / total) * 100 : 0;

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <div className="animate-pulse">
          <div className="h-4 bg-gray-200 rounded w-1/3 mb-4"></div>
          <div className="h-40 bg-gray-200 rounded"></div>
        </div>
      </div>
    );
  }

  if (total === 0) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Usage Breakdown</h3>
        <div className="flex items-center justify-center h-40 text-gray-500">
          No usage data available
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h3 className="text-lg font-medium text-gray-900 mb-4">Usage Breakdown</h3>
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-4 h-4 bg-blue-500 rounded"></div>
            <span className="text-sm text-gray-700">Web App</span>
          </div>
          <div className="text-right">
            <div className="text-sm font-medium">{webappPercentage.toFixed(1)}%</div>
            <div className="text-xs text-gray-500">${webappCost.toFixed(4)}</div>
          </div>
        </div>
        
        <div className="w-full bg-gray-200 rounded-full h-3">
          <div 
            className="bg-blue-500 h-3 rounded-full transition-all duration-300" 
            style={{ width: `${webappPercentage}%` }}
          ></div>
        </div>

        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-4 h-4 bg-purple-500 rounded"></div>
            <span className="text-sm text-gray-700">API Keys</span>
          </div>
          <div className="text-right">
            <div className="text-sm font-medium">{apiPercentage.toFixed(1)}%</div>
            <div className="text-xs text-gray-500">${apiCost.toFixed(4)}</div>
          </div>
        </div>
        
        <div className="w-full bg-gray-200 rounded-full h-3">
          <div 
            className="bg-purple-500 h-3 rounded-full transition-all duration-300" 
            style={{ width: `${apiPercentage}%` }}
          ></div>
        </div>
      </div>
    </div>
  );
};

const FilterButtons: React.FC<{
  currentFilter: UsageType | null;
  onFilterChange: (filter: UsageType | null) => void;
  loading: boolean;
}> = ({ currentFilter, onFilterChange, loading }) => {
  const filters = [
    { label: "All", value: null },
    { label: "Web App", value: UsageType.WEBAPP },
    { label: "API Keys", value: UsageType.API },
  ];

  return (
    <div className="flex space-x-2">
      {filters.map((filter) => (
        <button
          key={filter.label}
          onClick={() => onFilterChange(filter.value)}
          disabled={loading}
          className={`px-4 py-2 rounded-md text-sm font-medium transition-colors disabled:opacity-50 ${
            currentFilter === filter.value
              ? "bg-blue-600 text-white"
              : "bg-gray-100 text-gray-700 hover:bg-gray-200"
          }`}
        >
          {filter.label}
        </button>
      ))}
    </div>
  );
};

const UsageHistoryTable: React.FC<{
  items: UsageLogItem[];
  loading: boolean;
  hasMore: boolean;
  onLoadMore: () => void;
}> = ({ items, loading, hasMore, onLoadMore }) => {
  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 4,
    }).format(amount);
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString();
  };

  const getUsageTypeColor = (type: UsageType) => {
    switch (type) {
      case UsageType.WEBAPP:
        return "bg-blue-100 text-blue-800";
      case UsageType.API:
        return "bg-purple-100 text-purple-800";
      default:
        return "bg-gray-100 text-gray-800";
    }
  };

  const getUsageTypeLabel = (type: UsageType) => {
    switch (type) {
      case UsageType.WEBAPP:
        return "Web App";
      case UsageType.API:
        return "API Key";
      default:
        return type;
    }
  };

  if (loading && items.length === 0) {
    return (
      <div className="bg-white rounded-lg shadow">
        <div className="animate-pulse p-6">
          <div className="h-4 bg-gray-200 rounded w-1/4 mb-4"></div>
          <div className="space-y-3">
            {[...Array(5)].map((_, i) => (
              <div key={i} className="grid grid-cols-6 gap-4">
                <div className="h-4 bg-gray-200 rounded"></div>
                <div className="h-4 bg-gray-200 rounded"></div>
                <div className="h-4 bg-gray-200 rounded"></div>
                <div className="h-4 bg-gray-200 rounded"></div>
                <div className="h-4 bg-gray-200 rounded"></div>
                <div className="h-4 bg-gray-200 rounded"></div>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow overflow-hidden">
      <div className="px-6 py-4 border-b border-gray-200">
        <h3 className="text-lg font-medium text-gray-900">Usage History</h3>
      </div>
      
      {items.length === 0 ? (
        <div className="p-6 text-center text-gray-500">
          No usage history found.
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Date & Time
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Type
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Model
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Tokens
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Cost
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Source
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {items.map((item) => (
                <tr key={item.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {formatDate(item.created_at)}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex px-2 py-1 text-xs font-medium rounded-full ${getUsageTypeColor(item.usage_type)}`}>
                      {getUsageTypeLabel(item.usage_type)}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-mono text-gray-900">
                    {item.model || 'N/A'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    <div className="space-y-1">
                      <div>P: {item.prompt_tokens.toLocaleString()}</div>
                      <div>C: {item.completion_tokens.toLocaleString()}</div>
                      <div className="font-medium">T: {item.total_tokens.toLocaleString()}</div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-green-600">
                    {formatCurrency(item.cost)}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {item.usage_type === UsageType.API && item.api_key_id && (
                      <span className="font-mono text-xs">
                        Key: {item.api_key_id.substring(0, 8)}...
                      </span>
                    )}
                    {item.usage_type === UsageType.WEBAPP && item.conversation_id && (
                      <span className="font-mono text-xs">
                        Chat: {item.conversation_id.substring(0, 8)}...
                      </span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      
      {hasMore && (
        <div className="px-6 py-4 border-t border-gray-200">
          <button
            onClick={onLoadMore}
            disabled={loading}
            className="w-full bg-gray-100 text-gray-700 py-2 px-4 rounded-md hover:bg-gray-200 transition-colors disabled:opacity-50"
          >
            {loading ? 'Loading...' : 'Load More'}
          </button>
        </div>
      )}
    </div>
  );
};

const UsagePage: React.FC = () => {
  const {
    totalSummary,
    webappSummary,
    apiSummary,
    usageHistory,
    totalHistoryCount,
    summaryLoading,
    historyLoading,
    error,
    currentFilter,
    setFilter,
    loadMoreHistory,
    refreshData,
    clearError,
  } = useUsage();

  const hasMoreHistory = usageHistory.length < totalHistoryCount;

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="container mx-auto px-4 max-w-7xl">
        {/* Header */}
        <div className="mb-8">
          <div className="flex justify-between items-center">
            <div>
              <h1 className="text-3xl font-bold text-gray-900 mb-2">Usage Analytics</h1>
              <p className="text-gray-600">Monitor your AI service usage and costs</p>
            </div>
            <button
              onClick={refreshData}
              disabled={summaryLoading}
              className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
              {summaryLoading ? 'Refreshing...' : 'Refresh Data'}
            </button>
          </div>
        </div>

        {/* Error Display */}
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-md mb-6">
            <div className="flex justify-between items-center">
              <span>{error}</span>
              <button
                onClick={clearError}
                className="text-red-700 hover:text-red-900 font-medium"
              >
                ×
              </button>
            </div>
          </div>
        )}

        {/* Summary Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <SummaryCard
            title="Total Usage"
            cost={totalSummary?.cost || 0}
            tokens={totalSummary?.total_tokens || 0}
            loading={summaryLoading}
            color="bg-gray-400"
          />
          <SummaryCard
            title="Web App Usage"
            cost={webappSummary?.cost || 0}
            tokens={webappSummary?.total_tokens || 0}
            loading={summaryLoading}
            color="bg-blue-500"
          />
          <SummaryCard
            title="API Key Usage"
            cost={apiSummary?.cost || 0}
            tokens={apiSummary?.total_tokens || 0}
            loading={summaryLoading}
            color="bg-purple-500"
          />
        </div>

        {/* Usage Breakdown Chart */}
        <div className="mb-8">
          <UsageBreakdownChart
            webappCost={webappSummary?.cost || 0}
            apiCost={apiSummary?.cost || 0}
            loading={summaryLoading}
          />
        </div>

        {/* Usage History Section */}
        <div className="space-y-6">
          <div className="flex justify-between items-center">
            <h2 className="text-xl font-semibold text-gray-900">Usage History</h2>
            <FilterButtons
              currentFilter={currentFilter}
              onFilterChange={setFilter}
              loading={historyLoading}
            />
          </div>

          <UsageHistoryTable
            items={usageHistory}
            loading={historyLoading}
            hasMore={hasMoreHistory}
            onLoadMore={loadMoreHistory}
          />
        </div>
      </div>
    </div>
  );
};

export default UsagePage;