import React, { useState, useEffect } from 'react';
import { GitCompare, ArrowRight, BarChart2, Table as TableIcon, Sparkles, TrendingUp, TrendingDown } from 'lucide-react';
import { getComparisonsList, runComparison } from '../services/api';

import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Legend
} from 'recharts';

export default function Comparisons({ datasetId }) {
  const [recommended, setRecommended] = useState([]);
  const [selectedComp, setSelectedComp] = useState(null);
  const [compResult, setCompResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const [viewMode, setViewMode] = useState('table'); // 'table' | 'chart'

  useEffect(() => {
    if (datasetId) {
      getComparisonsList(datasetId).then(list => {
        setRecommended(list);
        if (list.length > 0) {
          handleSelectComparison(list[0]);
        }
      }).catch(console.error);
    }
  }, [datasetId]);

  const handleSelectComparison = async (rule) => {
    setSelectedComp(rule);
    setLoading(true);
    try {
      const dimToQuery = rule.id || rule.actual_col || rule.dim;
      const res = await runComparison(datasetId, dimToQuery);
      setCompResult(res);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const isYoY = compResult?.comparison_type === 'yoy_leads' || compResult?.comparison_type === 'yoy_cucet';

  return (
    <div className="space-y-6 pb-12">
      <div>
        <h2 className="text-2xl font-bold text-white tracking-tight">Automatic Comparison Engine</h2>
        <p className="text-xs text-slate-400">Discover YoY metric comparisons (PY Leads vs CY Leads, PY CUCET vs CY CUCET), channel conversion, and program demand.</p>
      </div>

      {/* Recommended Comparisons Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
        {recommended.map((rule) => {
          const isSelected = selectedComp?.id === rule.id;
          const isYoYCard = rule.id.includes('yoy') || rule.id.includes('py_vs_cy');
          return (
            <button
              key={rule.id}
              onClick={() => handleSelectComparison(rule)}
              className={`p-4 rounded-xl text-left border transition-all ${
                isSelected
                  ? 'bg-indigo-600/20 border-indigo-500 shadow-lg shadow-indigo-500/20 scale-[1.01]'
                  : isYoYCard
                  ? 'bg-purple-900/20 border-purple-500/40 hover:border-purple-400'
                  : 'bg-slate-900/80 border-slate-800 hover:border-slate-700'
              }`}
            >
              <div className="flex items-center justify-between mb-2">
                <span className={`text-[10px] font-bold uppercase tracking-wider ${isYoYCard ? 'text-purple-400' : 'text-indigo-400'}`}>
                  {isYoYCard ? 'YoY Metric Comparison' : 'Comparison'}
                </span>
                <GitCompare className={`h-4 w-4 ${isYoYCard ? 'text-purple-400' : 'text-indigo-400'}`} />
              </div>
              <h4 className="text-xs font-bold text-white">{rule.title}</h4>
              <p className="text-[11px] text-slate-400 mt-1 line-clamp-1">{rule.description}</p>
            </button>
          );
        })}
      </div>

      {/* Active Comparison Display Box */}
      {compResult && (
        <div className="glass-card rounded-2xl p-6 border border-slate-800 space-y-6">
          {/* Header & Controls */}
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 pb-4">
            <div>
              <h3 className="text-base font-bold text-white flex items-center gap-2">
                {selectedComp?.title || compResult.dimension}
                {isYoY && <span className="px-2 py-0.5 rounded text-[10px] bg-purple-500/20 text-purple-300 font-mono font-bold">YoY Direct Analysis</span>}
              </h3>
              <p className="text-xs text-indigo-400 flex items-center gap-1.5 mt-1 font-medium">
                <Sparkles className="h-3.5 w-3.5" />
                {compResult.summary}
              </p>
            </div>

            <div className="flex items-center gap-1 bg-slate-900 p-1 rounded-xl border border-slate-800">
              <button
                onClick={() => setViewMode('table')}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold ${
                  viewMode === 'table' ? 'bg-indigo-600 text-white' : 'text-slate-400'
                }`}
              >
                <TableIcon className="h-3.5 w-3.5" /> Table View
              </button>
              <button
                onClick={() => setViewMode('chart')}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold ${
                  viewMode === 'chart' ? 'bg-indigo-600 text-white' : 'text-slate-400'
                }`}
              >
                <BarChart2 className="h-3.5 w-3.5" /> Comparative Chart
              </button>
            </div>
          </div>

          {/* YoY Overview Summary Pill */}
          {isYoY && (
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 p-4 rounded-xl bg-slate-900/90 border border-slate-800">
              <div>
                <span className="text-[10px] text-slate-400 font-bold uppercase block">Previous Year (PY Total)</span>
                <span className="text-lg font-extrabold text-slate-200 font-mono">{compResult.total_py?.toLocaleString()}</span>
              </div>
              <div>
                <span className="text-[10px] text-slate-400 font-bold uppercase block">Current Year (CY Total)</span>
                <span className="text-lg font-extrabold text-indigo-400 font-mono">{compResult.total_cy?.toLocaleString()}</span>
              </div>
              <div>
                <span className="text-[10px] text-slate-400 font-bold uppercase block">Net Difference</span>
                <span className={`text-lg font-extrabold font-mono ${compResult.net_difference >= 0 ? 'text-emerald-400' : 'text-rose-400'}`}>
                  {compResult.net_difference >= 0 ? `+${compResult.net_difference?.toLocaleString()}` : compResult.net_difference?.toLocaleString()}
                </span>
              </div>
              <div>
                <span className="text-[10px] text-slate-400 font-bold uppercase block">Overall YoY Growth</span>
                <span className={`text-lg font-extrabold font-mono ${compResult.overall_growth_pct >= 0 ? 'text-emerald-400' : 'text-rose-400'}`}>
                  {compResult.overall_growth_pct >= 0 ? `+${compResult.overall_growth_pct}%` : `${compResult.overall_growth_pct}%`}
                </span>
              </div>
            </div>
          )}

          {/* Comparison Table View */}
          {viewMode === 'table' ? (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400 font-bold uppercase text-[10px]">
                    <th className="pb-3">{compResult.dimension} Category</th>
                    {isYoY ? (
                      <>
                        <th className="pb-3 text-right">PY Value (Previous Year)</th>
                        <th className="pb-3 text-right">CY Value (Current Year)</th>
                        <th className="pb-3 text-right">Net Change</th>
                        <th className="pb-3 text-right">YoY Growth %</th>
                      </>
                    ) : (
                      <>
                        <th className="pb-3 text-right">Leads / Volume</th>
                        <th className="pb-3 text-right">Admissions</th>
                        <th className="pb-3 text-right">Conversion Rate %</th>
                      </>
                    )}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 font-mono">
                  {(compResult.rows || []).map((r, idx) => (
                    <tr key={idx} className="hover:bg-slate-800/40">
                      <td className="py-3 font-semibold text-slate-200">{r.dimension_value}</td>
                      {isYoY ? (
                        <>
                          <td className="py-3 text-right text-slate-300">{(r.py_value || 0).toLocaleString()}</td>
                          <td className="py-3 text-right text-indigo-400 font-bold">{(r.cy_value || 0).toLocaleString()}</td>
                          <td className={`py-3 text-right font-bold ${r.net_difference >= 0 ? 'text-emerald-400' : 'text-rose-400'}`}>
                            {r.net_difference >= 0 ? `+${r.net_difference?.toLocaleString()}` : r.net_difference?.toLocaleString()}
                          </td>
                          <td className={`py-3 text-right font-extrabold ${r.growth_pct >= 0 ? 'text-emerald-400' : r.growth_pct === null ? 'text-slate-500' : 'text-rose-400'}`}>
                            {r.growth_pct !== null ? `${r.growth_pct}%` : 'N/A'}
                          </td>
                        </>
                      ) : (
                        <>
                          <td className="py-3 text-right text-indigo-400">{(r.leads || r.cy_leads || 0).toLocaleString()}</td>
                          <td className="py-3 text-right text-emerald-400">{(r.admissions || r.cy_admission || 0).toLocaleString()}</td>
                          <td className="py-3 text-right font-bold text-amber-400">{r.conversion_rate_pct || 0}%</td>
                        </>
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            /* Comparative Chart View */
            <div style={{ width: '100%', height: 360 }}>
              <ResponsiveContainer>
                {isYoY ? (
                  <BarChart data={compResult.rows}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.4} />
                    <XAxis dataKey="dimension_value" stroke="#94a3b8" fontSize={11} tickLine={false} />
                    <YAxis stroke="#94a3b8" fontSize={11} tickLine={false} />
                    <Tooltip contentStyle={{ backgroundColor: '#1e293b', borderColor: '#334155', borderRadius: '12px', color: '#fff', fontSize: '12px' }} />
                    <Legend wrapperStyle={{ fontSize: '12px', color: '#cbd5e1' }} />
                    <Bar dataKey="py_value" name="Previous Year (PY)" fill="#64748b" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="cy_value" name="Current Year (CY)" fill="#6366f1" radius={[4, 4, 0, 0]} />
                  </BarChart>
                ) : (
                  <BarChart data={compResult.rows}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.4} />
                    <XAxis dataKey="dimension_value" stroke="#94a3b8" fontSize={11} tickLine={false} />
                    <YAxis stroke="#94a3b8" fontSize={11} tickLine={false} />
                    <Tooltip contentStyle={{ backgroundColor: '#1e293b', borderColor: '#334155', borderRadius: '12px', color: '#fff', fontSize: '12px' }} />
                    <Bar dataKey={compResult.rows?.[0]?.cy_leads ? 'cy_leads' : 'leads'} fill="#6366f1" radius={[6, 6, 0, 0]} />
                  </BarChart>
                )}
              </ResponsiveContainer>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
