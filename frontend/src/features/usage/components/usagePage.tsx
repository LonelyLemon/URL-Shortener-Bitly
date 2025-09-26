import React from "react";
import { useUsage } from "./usageProvider";
import { UsageType, UsageFeature, type UsageLogItem } from "../types/usageTypes";
import { getGroupedSummaryByFeature, getTimeseries } from "../api/usageAPI";


// ---------- Helper ----------
const currency = (v: number) => new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", minimumFractionDigits: 4 }).format(v || 0);

const number = (v: number) => new Intl.NumberFormat("en-US").format(v || 0);

// ---------- UI ----------
const KPI: React.FC<{ label: string; value: string; hint?: string }> = ({ label, value, hint }) => (
  <div>
    <div className="text-xs text-gray-500">{label}</div>
    <div className="text-xl font-semibold text-gray-900">{value}</div>
    {hint && <div className="text-[11px] text-gray-500 mt-0.5">{hint}</div>}
  </div>
);

const Card: React.FC<{ title: string; children: React.ReactNode }> = ({ title, children }) => (
  <div className="bg-white rounded-lg shadow p-6">
    <div className="flex items-center justify-between mb-4">
      <h3 className="text-lg font-medium text-gray-900">{title}</h3>
    </div>
    <div className="grid grid-cols-2 gap-4 md:grid-cols-3">{children}</div>
  </div>
);

const Segmented: React.FC<{
  options: { label: string; value: string }[];
  value: string;
  onChange: (v: string) => void;
}> = ({ options, value, onChange }) => (
  <div className="inline-flex rounded-md bg-gray-100 p-1">
    {options.map((o) => (
      <button
        key={o.value}
        onClick={() => onChange(o.value)}
        className={`px-3 py-1.5 text-sm rounded-md transition-colors ${
          value === o.value ? "bg-white shadow text-gray-900" : "text-gray-600 hover:text-gray-900"
        }`}
      >
        {o.label}
      </button>
    ))}
  </div>
)

const UsagePage: React.FC = () => {
  const {
    totalSummary,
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
  
  const [featureSummary, setFeatureSummary] = React.useState<{
    responses: { requests: number; prompt_tokens: number; cost: number };
    files: { requests: number };
  }>({ responses: { requests: 0, prompt_tokens: 0, cost: 0 }, files: { requests: 0 } });
  const [featureLoading, setFeatureLoading] = React.useState(false);

  const [selectedFeature, setSelectedFeature] = React.useState<UsageFeature>(UsageFeature.RESPONSES);
  const [metric, setMetric] = React.useState<"requests" | "tokens" | "cost">("requests");
  const [series, setSeries] = React.useState<{ date: string; value: number }[]>([]);

  React.useEffect(() => {
    let mounted = true;
    (async () => {
      try {
        setFeatureLoading(true);
        const usage_type = currentFilter || undefined;
        const grouped = await getGroupedSummaryByFeature({usage_type});

        const byKey = grouped.items.reduce((acc, it) => {
          acc[it.key] = it;
          return acc;
        // eslint-disable-next-line @typescript-eslint/no-explicit-any
        }, {} as Record<string, any>);
        const responses = byKey[UsageFeature.RESPONSES] || { requests: 0, prompt_tokens: 0, cost: 0 };
        const files = byKey[UsageFeature.FILES] || { requests: 0 };
        if (!mounted) return;
        setFeatureSummary({
          responses: {
            requests: responses.requests || 0,
            prompt_tokens: responses.prompt_tokens || 0,
            cost: responses.cost || 0,
          },
          files: { requests: files.requests || 0 },
        });

        const ts = await getTimeseries({ usage_feature: selectedFeature, usage_type, interval: "day" });
        if (!mounted) return;
        const mapped = ts.map((p) => ({
          date: p.date,
          value: metric === "requests" ? p.requests : metric === "tokens" ? p.tokens : p.cost,
        }));
        setSeries(mapped);
      } catch (e) {
        console.error(e);
      } finally {
        if (mounted) setFeatureLoading(false);
      }
    })();
    return ()=> {
      mounted = false;
    };
  }, [currentFilter, selectedFeature, metric]);

  const hasMoreHistory = usageHistory.length < totalHistoryCount;

  const [historyFeatureFilter, setHistoryFeatureFilter] = React.useState<"all" | UsageFeature>("all");
  const filteredHistory: UsageLogItem[] = React.useMemo(() => {
    if (historyFeatureFilter === "all") return usageHistory;
    return usageHistory.filter((x) => x.usage_feature === historyFeatureFilter);
  }, [usageHistory, historyFeatureFilter]);

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="container mx-auto px-4 max-w-7xl">
        {/* Header */}
        <div className="mb-8 flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 mb-1">Usage Analytics</h1>
            <p className="text-gray-600">Monitor your AI usage by feature</p>
          </div>
          <div className="flex items-center gap-3">
            <Segmented
              options={[
                { label: "Requests", value: "requests" },
                { label: "Tokens", value: "tokens" },
                { label: "Cost", value: "cost" },
              ]}
              value="metric"
              // eslint-disable-next-line @typescript-eslint/no-explicit-any
              onChange={(v) => setMetric(v as any)}
            />
            <button
              onClick={refreshData}
              disabled={summaryLoading || featureLoading}
              className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50"
            >
              {summaryLoading || featureLoading ? "Refreshing..." : "Refresh"}
            </button>
          </div>
        </div>

        {/* Error */}
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-md mb-6 flex justify-between">
            <span>{error}</span>
            <button onClick={clearError} className="font-medium">X</button>
          </div>
        )}

        {/* Feature Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
          <Card title="Chat Responses">
            <KPI label="Requests" value={number(featureSummary.responses.requests)} />
            <KPI label="Input Tokens" value={number(featureSummary.responses.prompt_tokens)} hint="Sum of prompt tokens" />
            <KPI label="Cost" value={currency(featureSummary.responses.cost)} />
          </Card>


          <Card title="File Search">
            <KPI label="Requests" value={number(featureSummary.files.requests)} />
            <KPI label="Tokens" value="—" hint="Not billed by tokens" />
            <KPI label="Cost" value={currency(0)} />
          </Card>
        </div>

        {/* Simple Time Series */}
        <div className="bg-white rounded-lg shadow p-6 mb-8">
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-lg font-medium text-gray-900">Activity over time</h3>
            <div className="flex items-center gap-3">
              <Segmented
                options={[
                  { label: "Responses", value: UsageFeature.RESPONSES },
                  { label: "Files", value: UsageFeature.FILES },
                ]}
                value={selectedFeature}
                onChange={(v) => setSelectedFeature(v as UsageFeature)}
              />
            </div>
          </div>

          {featureLoading ? (
            <div className="h-28 bg-gray-100 animate-pulse rounded" />
          ) : series.length === 0 ? (
            <div className="text-gray-500">No data available.</div>
          ) : (
            <div className="space-y-2">
              {series.map((p) => (
                <div key={p.date} className="flex items-center gap-3">
                  <div className="w-24 text-sm text-gray-600">{p.date}</div>
                    <div className="flex-1 h-2 bg-gray-200 rounded">
                      <div
                        className="h-2 bg-blue-500 rounded"
                        style={{ width: `${Math.min(100, (p.value / Math.max(...series.map((s) => s.value || 1))) * 100)}%` }}
                      />
                    </div>
                  <div className="w-20 text-right text-sm text-gray-700">
                    {metric === "cost" ? currency(p.value) : number(p.value)}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* History headers + filter */}
        <div className="flex justify-between items-center mb-3">
          <h2 className="text-xl font-semibold text-gray-900">Usage History</h2>
          <div className="flex items-center gap-2">
            <Segmented 
              options={[
                { label: "All", value: "all" },
                { label: "Responses", value: UsageFeature.RESPONSES },
                { label: "Files", value: UsageFeature.FILES },
              ]}
              value={historyFeatureFilter}
              // eslint-disable-next-line @typescript-eslint/no-explicit-any
              onChange={(v) => setHistoryFeatureFilter(v as any)}
            />
            <Segmented
              options={[
                { label: "All", value: "" },
                { label: "Web App", value: UsageType.WEBAPP },
                { label: "API Keys", value: UsageType.API },
              ]}
              value={currentFilter || ""}
              onChange={(v) => setFilter((v as UsageType) || null)}
            />
          </div>
        </div>

        {/* History Table */}
        <div className="bg-white rounded-lg shadow overflow-hidden">
          <div className="px-6 py-4 border-b border-gray-200">
            <h3 className="text-lg font-medium text-gray-900">Entries</h3>
          </div>

          {historyLoading && filteredHistory.length === 0 ? (
            <div className="p-6 text-gray-500">Loading...</div>
          ) : filteredHistory.length === 0 ? (
            <div className="p-6 text-center text-gray-500">No usage history found.</div>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Date & Time</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Origin</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Feature</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Model</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Tokens</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Cost</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Source</th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {filteredHistory.map((item) => (
                    <tr key={item.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{new Date(item.created_at).toLocaleString()}</td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`inline-flex px-2 py-1 text-xs font-medium rounded-full ${
                          item.usage_type === UsageType.API
                          ? "bg-purple-100 text-purple-800"
                          : "bg-blue-100 text-blue-800"
                        }`}>
                          {item.usage_type === UsageType.API ? "API Key" : "Web App"}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        {item.usage_feature === UsageFeature.FILES ? "Files" : "Responses"}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-mono text-gray-900">{item.model || "N/A"}</td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        {item.usage_feature === UsageFeature.FILES ? (
                          <span className="text-gray-500">—</span>
                        ) : (
                          <div className="space-y-1">
                            <div>Prompt: {item.prompt_tokens.toLocaleString()}</div>
                            <div>Completion: {item.completion_tokens.toLocaleString()}</div>
                            <div className="font-medium">Total: {item.total_tokens.toLocaleString()}</div>
                          </div>
                        )}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-green-600">{currency(item.cost)}</td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {item.usage_type === UsageType.API && item.api_key_id && (
                          <span className="font-mono text-xs">Key: {item.api_key_id.substring(0, 8)}...</span>
                        )}
                        {item.usage_type === UsageType.WEBAPP && item.conversation_id && (
                          <span className="font-mono text-xs">Chat: {item.conversation_id.substring(0, 8)}...</span>
                        )}
                      </td>
                    </tr>) )}
                </tbody>
              </table>
            </div>
          )}

          {hasMoreHistory && (
            <div className="px-6 py-4 border-t border-gray-200">
              <button 
                onClick={loadMoreHistory}
                disabled={historyLoading}
                className="w-full bg-gray-100 text-gray-700 py-2 px-4 rounded-md hover:bg-gray-200 transition-colors disabled:opacity-50"
              >
                {historyLoading ? "Loading..." : "Load More"}
              </button>
            </div>
          )}
        </div>

        {/* Totals Footer */}
        <div className="mt-6 text-sm text-gray-600">
          <span className="mr-4">Total Cost: <strong>{currency(totalSummary?.cost || 0)}</strong></span>
          <span>Total Tokens: <strong>{number(totalSummary?.total_tokens || 0)}</strong></span>
        </div>
      </div>
    </div>
  );
};

export default UsagePage;