import React, { useState, useEffect } from 'react';
import { getProfile } from '../services/api';
import { FileText, Layers, Hash, AlertTriangle } from 'lucide-react';

export default function Profile({ datasetId }) {
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (datasetId) {
      setLoading(true);
      getProfile(datasetId)
        .then(setProfile)
        .catch(console.error)
        .finally(() => setLoading(false));
    }
  }, [datasetId]);

  if (loading || !profile) {
    return <div className="p-8 text-center text-slate-500 animate-pulse font-medium">Profiling dataset statistics...</div>;
  }

  const cols = Object.values(profile.column_profiles || {});

  return (
    <div className="space-y-6 pb-12">
      <div>
        <h2 className="text-2xl font-bold text-white tracking-tight">Dataset Profile & Schema Statistics</h2>
        <p className="text-xs text-slate-400">Detailed dataset-level and column-level distributions, unique cardinalities, and missingness metrics.</p>
      </div>

      {/* Overview Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="glass-card rounded-2xl p-4">
          <p className="text-xs text-slate-400 font-medium">Total Rows</p>
          <h3 className="text-xl font-extrabold text-white mt-1">{profile.total_rows?.toLocaleString()}</h3>
        </div>
        <div className="glass-card rounded-2xl p-4">
          <p className="text-xs text-slate-400 font-medium">Total Columns</p>
          <h3 className="text-xl font-extrabold text-white mt-1">{profile.total_columns}</h3>
        </div>
        <div className="glass-card rounded-2xl p-4">
          <p className="text-xs text-slate-400 font-medium">Numerical Columns</p>
          <h3 className="text-xl font-extrabold text-indigo-400 mt-1">{profile.numerical_count}</h3>
        </div>
        <div className="glass-card rounded-2xl p-4">
          <p className="text-xs text-slate-400 font-medium">Overall Missing Cells</p>
          <h3 className="text-xl font-extrabold text-amber-400 mt-1">{profile.missing_pct}%</h3>
        </div>
      </div>

      {/* Column Profiles Grid */}
      <div className="glass-card rounded-2xl p-6 border border-slate-800">
        <h3 className="text-sm font-bold text-slate-200 mb-4">Column-Level Distributions</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400 font-bold uppercase text-[10px]">
                <th className="pb-3">Column Name</th>
                <th className="pb-3">Data Type</th>
                <th className="pb-3">Null Count</th>
                <th className="pb-3">Null %</th>
                <th className="pb-3">Distinct Values</th>
                <th className="pb-3">Key Metrics / Top Values</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-mono">
              {cols.map((col, idx) => (
                <tr key={idx} className="hover:bg-slate-800/40">
                  <td className="py-3 font-semibold text-slate-200">{col.name}</td>
                  <td className="py-3 text-indigo-400">{col.duckdb_dtype}</td>
                  <td className="py-3 text-slate-300">{col.null_count?.toLocaleString()}</td>
                  <td className="py-3">
                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${col.null_pct > 50 ? 'bg-amber-500/20 text-amber-400' : 'text-slate-400'}`}>
                      {col.null_pct}%
                    </span>
                  </td>
                  <td className="py-3 text-slate-300">{col.distinct_count?.toLocaleString()}</td>
                  <td className="py-3 text-[11px]">
                    {col.type === 'Numerical' ? (
                      <span className="text-slate-300">
                        min: {col.min}, max: {col.max}, avg: {col.mean}, median: {col.median}, IQR: {col.iqr}
                      </span>
                    ) : col.top_values ? (
                      <span className="text-slate-400 truncate max-w-[300px] block">
                        {col.top_values.map(v => `${v.value} (${v.count.toLocaleString()})`).join(', ')}
                      </span>
                    ) : col.is_identifier ? (
                      <span className="text-purple-400 font-sans font-semibold">High-cardinality Identifier</span>
                    ) : null}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
