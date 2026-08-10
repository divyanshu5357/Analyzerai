import React, { useState, useEffect } from 'react';
import { Users, GraduationCap, CreditCard, Percent, TrendingUp, Sparkles } from 'lucide-react';
import KPI from '../components/KPI';
import Chart from '../components/Chart';
import { getAnalytics } from '../services/api';

export default function Dashboard({ datasetId }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (datasetId) {
      setLoading(true);
      getAnalytics(datasetId)
        .then(setData)
        .catch(console.error)
        .finally(() => setLoading(false));
    }
  }, [datasetId]);

  if (loading || !data) {
    return (
      <div className="p-8 text-center text-slate-500 animate-pulse font-medium">
        Loading College Analytics & Funnel Overview...
      </div>
    );
  }

  const funnel = data.funnel || {};
  const insights = data.insights || [];

  return (
    <div className="space-y-6 pb-12">
      {/* Top Header */}
      <div>
        <h2 className="text-2xl font-bold text-white tracking-tight">College Performance Executive Overview</h2>
        <p className="text-xs text-slate-400">Automated key performance indicators, lead conversion funnel, and top performance metrics.</p>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-[#0b0f19] sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KPI
          title="Total Leads / Enquiries"
          value={funnel.total_leads?.toLocaleString() || '0'}
          subtitle="Total dataset lead volume"
          icon={Users}
          color="indigo"
        />
        <KPI
          title="Confirmed Admissions"
          value={funnel.admissions?.toLocaleString() || '0'}
          subtitle={`${funnel.admission_rate_pct || 0}% overall conversion`}
          icon={GraduationCap}
          color="emerald"
        />
        <KPI
          title="Prospectus Payments"
          value={funnel.prospectus_payments?.toLocaleString() || '0'}
          subtitle={`${funnel.payment_rate_pct || 0}% payment rate`}
          icon={CreditCard}
          color="amber"
        />
        <KPI
          title="Payment-to-Admission"
          value={`${funnel.payment_to_admission_rate_pct || 0}%`}
          subtitle="Conversion after payment"
          icon={Percent}
          color="cyan"
        />
      </div>

      {/* Funnel + Automated Insights Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Funnel Visualizer */}
        <div className="glass-card rounded-2xl p-6 lg:col-span-2 border border-slate-800">
          <h3 className="text-sm font-bold text-slate-200 mb-4 flex items-center gap-2">
            <TrendingUp className="h-4 w-4 text-indigo-400" />
            Lead Acquisition & Conversion Funnel
          </h3>
          <div className="space-y-4">
            {(funnel.funnel_steps || []).map((step, idx) => (
              <div key={idx} className="space-y-1.5">
                <div className="flex justify-between text-xs font-semibold">
                  <span className="text-slate-300">{step.step}</span>
                  <span className="text-indigo-400 font-mono">{step.count?.toLocaleString()} ({step.conversion_pct}%)</span>
                </div>
                <div className="h-3 w-full bg-slate-900 rounded-full overflow-hidden p-0.5 border border-slate-800">
                  <div
                    className="h-full bg-gradient-to-r from-indigo-500 via-purple-500 to-emerald-400 rounded-full transition-all duration-700"
                    style={{ width: `${Math.max(5, step.conversion_pct)}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Automated Insights Box */}
        <div className="glass-card rounded-2xl p-6 border border-slate-800">
          <h3 className="text-sm font-bold text-slate-200 mb-4 flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-indigo-400" />
            Automated Data Insights
          </h3>
          <div className="space-y-3">
            {insights.map((ins, idx) => (
              <div key={idx} className="p-3 rounded-xl bg-slate-900/80 border border-slate-800">
                <span className="text-[10px] font-bold uppercase tracking-wider text-indigo-400 block mb-1">
                  {ins.category} • {ins.title}
                </span>
                <p className="text-xs text-slate-300 leading-relaxed">{ins.description}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Breakdown Charts Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Chart
          title="Top 10 States by Lead Volume"
          data={data.state_breakdown}
          dataKey={data.state_breakdown?.[0]?.cy_leads ? 'cy_leads' : 'leads'}
          xAxisKey="dimension_value"
          type="bar"
        />
        <Chart
          title="Top Marketing Acquisition Sources"
          data={data.source_breakdown}
          dataKey={data.source_breakdown?.[0]?.cy_leads ? 'cy_leads' : 'leads'}
          xAxisKey="dimension_value"
          type="pie"
        />
      </div>
    </div>
  );
}
