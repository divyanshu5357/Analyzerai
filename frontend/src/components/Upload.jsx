import React, { useState } from 'react';
import { UploadCloud, FileSpreadsheet, CheckCircle2, Loader2, Sparkles, ArrowRight } from 'lucide-react';
import { uploadDataset } from '../services/api';

export default function Upload({ onUploadSuccess }) {
  const [isDragging, setIsDragging] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [currentStep, setCurrentStep] = useState(0);
  const [errorMessage, setErrorMessage] = useState(null);

  const steps = [
    'Uploading file...',
    'Reading dataset & detecting schema...',
    'Profiling dataset statistics...',
    'Cleaning & deriving admission outcomes...',
    'Generating college analytics & funnel...',
    'Discovering semantic comparisons...',
    'Preparing ML models & SHAP explanations...',
    'Ready'
  ];

  const handleFileSelect = async (file) => {
    if (!file) return;
    setIsProcessing(true);
    setErrorMessage(null);
    setCurrentStep(0);

    // Simulate progress stepper UI while backend DuckDB processes 850k+ rows
    const interval = setInterval(() => {
      setCurrentStep((prev) => (prev < steps.length - 2 ? prev + 1 : prev));
    }, 1200);

    try {
      const data = await uploadDataset(file);
      clearInterval(interval);
      setCurrentStep(steps.length - 1);
      setTimeout(() => {
        setIsProcessing(false);
        onUploadSuccess(data);
      }, 600);
    } catch (err) {
      clearInterval(interval);
      setIsProcessing(false);
      setErrorMessage(err.response?.data?.detail || err.message || 'Failed to process dataset');
    }
  };

  const onDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileSelect(e.dataTransfer.files[0]);
    }
  };

  return (
    <div className="min-h-[85vh] flex items-center justify-center p-6">
      <div className="max-w-2xl w-full">
        {/* Title Header */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 text-xs font-semibold mb-4">
            <Sparkles className="h-3.5 w-3.5 animate-spin" />
            Automated Intelligence Platform
          </div>
          <h2 className="text-3xl font-extrabold text-white tracking-tight mb-2">
            Turn Raw College Data Into Decisions
          </h2>
          <p className="text-sm text-slate-400 max-w-lg mx-auto leading-relaxed">
            Upload your dataset. Automatically clean it, analyze lead funnels, discover state/source comparisons, train ML models, and ask questions using AI.
          </p>
        </div>

        {/* Upload Box */}
        {!isProcessing ? (
          <div
            onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
            onDragLeave={() => setIsDragging(false)}
            onDrop={onDrop}
            className={`glass-card rounded-2xl p-10 text-center cursor-pointer border-2 border-dashed transition-all duration-300 ${
              isDragging
                ? 'border-indigo-500 bg-indigo-500/10 scale-[1.01]'
                : 'border-slate-700/80 hover:border-indigo-500/50 hover:bg-slate-800/40'
            }`}
          >
            <input
              type="file"
              accept=".csv,.xlsx,.xls,.parquet,.json"
              className="hidden"
              id="file-upload"
              onChange={(e) => e.target.files && handleFileSelect(e.target.files[0])}
            />
            <label htmlFor="file-upload" className="cursor-pointer block">
              <div className="h-16 w-16 mx-auto mb-4 rounded-2xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center text-indigo-400 shadow-inner">
                <UploadCloud className="h-8 w-8" />
              </div>

              <h3 className="text-lg font-bold text-slate-200 mb-1">
                Drop your college CSV, Parquet, or Excel file here
              </h3>
              <p className="text-xs text-slate-400 mb-6">
                Supports up to 1M+ rows (`Lead Dump Session 2024.csv`, `Data - Dump.csv`, CSV, XLSX, Parquet, JSON)
              </p>

              <span className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-semibold text-xs shadow-lg shadow-indigo-600/30 transition">
                Select File From Computer
                <ArrowRight className="h-3.5 w-3.5" />
              </span>
            </label>

            {errorMessage && (
              <div className="mt-6 p-3 rounded-lg bg-rose-500/10 border border-rose-500/20 text-rose-400 text-xs text-center font-medium">
                {errorMessage}
              </div>
            )}
          </div>
        ) : (
          /* Processing Stepper Screen */
          <div className="glass-card rounded-2xl p-8 border border-indigo-500/30">
            <div className="flex items-center gap-4 mb-6">
              <div className="h-12 w-12 rounded-xl bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center">
                <Loader2 className="h-6 w-6 text-indigo-400 animate-spin" />
              </div>
              <div>
                <h3 className="text-base font-bold text-white">Analyzing College Dataset</h3>
                <p className="text-xs text-slate-400">Processing records via DuckDB Parquet engine...</p>
              </div>
            </div>

            {/* Stepper Steps List */}
            <div className="space-y-3">
              {steps.map((step, idx) => {
                const isDone = idx < currentStep;
                const isCurrent = idx === currentStep;
                return (
                  <div
                    key={idx}
                    className={`flex items-center gap-3 text-xs p-2.5 rounded-lg border transition-all ${
                      isDone
                        ? 'bg-emerald-500/5 border-emerald-500/20 text-emerald-400 font-medium'
                        : isCurrent
                        ? 'bg-indigo-500/10 border-indigo-500/30 text-indigo-300 font-semibold'
                        : 'border-transparent text-slate-600'
                    }`}
                  >
                    {isDone ? (
                      <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0" />
                    ) : isCurrent ? (
                      <Loader2 className="h-4 w-4 text-indigo-400 animate-spin shrink-0" />
                    ) : (
                      <div className="h-4 w-4 rounded-full border border-slate-700 shrink-0" />
                    )}
                    <span>{step}</span>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
