import React, { useState, useEffect } from 'react';
import { ShieldCheck, AlertCircle, Info, Sparkles } from 'lucide-react';
import DataTable from '../components/DataTable';
import { getQuality } from '../services/api';

export default function CleanData({ datasetId }) {
  const [quality, setQuality] = useState(null);

  useEffect(() => {
    if (datasetId) {
      getQuality(datasetId).then(setQuality).catch(console.error);
    }
  }, [datasetId]);

  return (
    <div className="space-y-6 pb-12">
      <div>
        <h2 className="text-2xl font-bold text-white tracking-tight">Data Quality & Cleaned Dataset Grid</h2>
        <p className="text-xs text-slate-400">Automated cleaning score, semantic derived columns, and full interactive search table.</p>
      </div>

      {/* Data Quality Score Banner */}
      {quality && (
        <div className="glass-card rounded-2xl p-6 border border-slate-800 flex flex-col md:flex-row items-center justify-between gap-6">
          <div className="flex items-center gap-5">
            <div className="h-20 w-20 rounded-2xl bg-gradient-to-tr from-emerald-500/20 to-teal-500/10 border border-emerald-500/30 flex flex-col items-center justify-center">
              <span className="text-2xl font-extrabold text-emerald-400">{quality.quality_score}</span>
              <span className="text-[10px] text-slate-400 uppercase font-bold">/ 100</span>
            </div>
            <div>
              <h3 className="text-base font-bold text-white flex items-center gap-2">
                Data Quality Score
                <ShieldCheck className="h-5 w-5 text-emerald-400" />
              </h3>
              <p className="text-xs text-slate-400 max-w-xl mt-1 leading-relaxed">
                {quality.note || 'Dataset assessed for missingness, type integrity, and categorical whitespace formatting.'}
              </p>
            </div>
          </div>

          {quality.derived_columns && quality.derived_columns.length > 0 && (
            <div className="p-3 rounded-xl bg-indigo-500/10 border border-indigo-500/20 text-xs">
              <span className="font-bold text-indigo-400 flex items-center gap-1.5 mb-1">
                <Sparkles className="h-3.5 w-3.5" /> Derived Analytical Features
              </span>
              <div className="flex flex-wrap gap-1.5 mt-1">
                {quality.derived_columns.map(c => (
                  <span key={c} className="px-2 py-0.5 rounded bg-indigo-600/30 text-indigo-200 text-[10px] font-mono">
                    {c}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Interactive Grid Table */}
      <DataTable datasetId={datasetId} />
    </div>
  );
}
