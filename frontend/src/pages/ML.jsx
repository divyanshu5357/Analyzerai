import React, { useState, useEffect } from 'react';
import { Brain, Sparkles, CheckCircle, ShieldAlert, Cpu, BarChart2 } from 'lucide-react';
import { getMLResults } from '../services/api';
import Chart from '../components/Chart';

export default function ML({ datasetId }) {
  const [mlData, setMlData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (datasetId) {
      setLoading(true);
      getMLResults(datasetId)
        .then(setMlData)
        .catch(console.error)
        .finally(() => setLoading(false));
    }
  }, [datasetId]);

  if (loading || !mlData) {
    return (
      <div className="p-12 text-center text-slate-400 animate-pulse font-medium">
        <Brain className="h-8 w-8 mx-auto mb-2 text-indigo-400 animate-spin" />
        Training XGBoost, Random Forest, and Logistic Regression models via Scikit-Learn...
      </div>
    );
  }

  const bestModelName = mlData.best_model || 'Logistic Regression';
  const bestModelRes = mlData.model_results?.[bestModelName] || {};
  const shapFeatures = mlData.shap_feature_importance || [];

  return (
    <div className="space-y-6 pb-12">
      <div>
        <h2 className="text-2xl font-bold text-white tracking-tight">Automated Machine Learning & SHAP Intelligence</h2>
        <p className="text-xs text-slate-400">Target classification, model benchmark comparison, ROC-AUC metrics, and SHAP feature explanations.</p>
      </div>

      {/* Model Banner */}
      <div className="glass-card rounded-2xl p-6 border border-indigo-500/30 flex flex-wrap items-center justify-between gap-6">
        <div>
          <span className="text-[10px] font-bold uppercase tracking-wider text-indigo-400 block mb-1">Formulated ML Problem</span>
          <h3 className="text-lg font-extrabold text-white flex items-center gap-2">
            {mlData.task || 'Admission Prediction'}
            <Sparkles className="h-4 w-4 text-indigo-400" />
          </h3>
          <p className="text-xs text-slate-400 mt-1">
            Target Column: <span className="font-mono text-indigo-300 font-bold">{mlData.target_column}</span> (High-cardinality leakage IDs excluded)
          </p>
        </div>

        <div className="flex items-center gap-3">
          <div className="px-4 py-2 rounded-xl bg-indigo-600/20 border border-indigo-500/30 text-center">
            <p className="text-[10px] text-slate-400 font-semibold uppercase">Best Model</p>
            <p className="text-sm font-extrabold text-indigo-400">{bestModelName}</p>
          </div>
          <div className="px-4 py-2 rounded-xl bg-emerald-600/20 border border-emerald-500/30 text-center">
            <p className="text-[10px] text-slate-400 font-semibold uppercase">F1 Score</p>
            <p className="text-sm font-extrabold text-emerald-400">{bestModelRes.f1_score || 'N/A'}</p>
          </div>
          <div className="px-4 py-2 rounded-xl bg-purple-600/20 border border-purple-500/30 text-center">
            <p className="text-[10px] text-slate-400 font-semibold uppercase">ROC-AUC</p>
            <p className="text-sm font-extrabold text-purple-400">{bestModelRes.roc_auc || 'N/A'}</p>
          </div>
        </div>
      </div>

      {/* Model Benchmark Table + Confusion Matrix Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Benchmark Table */}
        <div className="glass-card rounded-2xl p-6 lg:col-span-2 border border-slate-800">
          <h3 className="text-sm font-bold text-slate-200 mb-4 flex items-center gap-2">
            <Cpu className="h-4 w-4 text-indigo-400" /> Model Performance Comparison
          </h3>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400 font-bold uppercase text-[10px]">
                  <th className="pb-3">Algorithm</th>
                  <th className="pb-3">Accuracy</th>
                  <th className="pb-3">Precision</th>
                  <th className="pb-3">Recall</th>
                  <th className="pb-3">F1 Score</th>
                  <th className="pb-3">ROC-AUC</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 font-mono">
                {Object.entries(mlData.model_results || {}).map(([name, m], idx) => {
                  const isBest = name === bestModelName;
                  return (
                    <tr key={idx} className={isBest ? 'bg-indigo-600/10 font-bold' : 'hover:bg-slate-800/40'}>
                      <td className="py-3 font-semibold text-slate-200 flex items-center gap-1.5">
                        {name}
                        {isBest && <span className="px-1.5 py-0.5 rounded text-[9px] bg-indigo-500 text-white font-sans">BEST</span>}
                      </td>
                      <td className="py-3 text-slate-300">{m.accuracy}</td>
                      <td className="py-3 text-slate-300">{m.precision}</td>
                      <td className="py-3 text-slate-300">{m.recall}</td>
                      <td className="py-3 text-emerald-400 font-bold">{m.f1_score}</td>
                      <td className="py-3 text-purple-400 font-bold">{m.roc_auc}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>

        {/* Confusion Matrix */}
        <div className="glass-card rounded-2xl p-6 border border-slate-800">
          <h3 className="text-sm font-bold text-slate-200 mb-4 flex items-center gap-2">
            <BarChart2 className="h-4 w-4 text-indigo-400" /> Confusion Matrix ({bestModelName})
          </h3>
          {bestModelRes.confusion_matrix ? (
            <div className="grid grid-cols-2 gap-3 text-center font-mono">
              <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/20">
                <span className="text-[10px] text-slate-400 uppercase block">True Negative</span>
                <span className="text-lg font-extrabold text-emerald-400">{bestModelRes.confusion_matrix[0][0]}</span>
              </div>
              <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/20">
                <span className="text-[10px] text-slate-400 uppercase block">False Positive</span>
                <span className="text-lg font-extrabold text-rose-400">{bestModelRes.confusion_matrix[0][1]}</span>
              </div>
              <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/20">
                <span className="text-[10px] text-slate-400 uppercase block">False Negative</span>
                <span className="text-lg font-extrabold text-rose-400">{bestModelRes.confusion_matrix[1][0]}</span>
              </div>
              <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/20">
                <span className="text-[10px] text-slate-400 uppercase block">True Positive</span>
                <span className="text-lg font-extrabold text-emerald-400">{bestModelRes.confusion_matrix[1][1]}</span>
              </div>
            </div>
          ) : (
            <p className="text-xs text-slate-500">Confusion matrix unavailable</p>
          )}
        </div>
      </div>

      {/* SHAP Feature Importance */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Chart
          title="SHAP Global Feature Importance (Top Factors Driving Admission)"
          data={shapFeatures}
          dataKey="importance"
          xAxisKey="feature"
          type="bar"
          height={320}
        />

        <div className="glass-card rounded-2xl p-6 border border-slate-800">
          <h3 className="text-sm font-bold text-slate-200 mb-4 flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-indigo-400" /> Key Model Impact Drivers
          </h3>
          <div className="space-y-3">
            {shapFeatures.map((f, idx) => (
              <div key={idx} className="flex items-center justify-between p-3 rounded-xl bg-slate-900/80 border border-slate-800">
                <div className="flex items-center gap-2.5">
                  <span className="h-6 w-6 rounded-lg bg-indigo-600/20 text-indigo-400 text-xs font-bold flex items-center justify-center border border-indigo-500/30 font-mono">
                    #{idx + 1}
                  </span>
                  <span className="text-xs font-semibold text-slate-200 font-mono">{f.feature}</span>
                </div>
                <span className="text-xs font-bold text-emerald-400 font-mono">
                  {(f.importance * 100).toFixed(1)}% Impact
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
