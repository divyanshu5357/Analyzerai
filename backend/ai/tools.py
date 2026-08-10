import duckdb
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from backend.database import db_manager
from backend.analytics.analytics import get_dimension_breakdown, get_time_trends
from backend.analytics.funnel import get_lead_funnel
from backend.profiling.profiler import profile_dataset
from backend.comparisons.comparison_engine import execute_yoy_comparison, execute_comparison
from backend.ml.training import train_and_evaluate_models

class AIToolExecutor:
    def __init__(self, dataset_id: str):
        self.dataset_id = dataset_id

    def get_dataset_summary(self) -> Dict[str, Any]:
        return profile_dataset(self.dataset_id)

    def get_funnel_summary(self) -> Dict[str, Any]:
        return get_lead_funnel(self.dataset_id)

    def query_yoy(self, metric: str = "leads", dimension: str = "Cluster") -> str:
        comp_type = "yoy_cucet" if "cucet" in metric.lower() else "yoy_leads"
        res = execute_yoy_comparison(self.dataset_id, comp_type, dimension)
        
        m_label = res.get("metric_label", "Leads")
        py_tot = res.get("total_py", 0)
        cy_tot = res.get("total_cy", 0)
        diff = res.get("net_difference", 0)
        growth = res.get("overall_growth_pct", 0)
        rows = res.get("rows", [])
        
        top_str = ""
        if rows:
            t = rows[0]
            top_str = f" Highest growth category is '{t.get('dimension_value')}' which moved from {t.get('py_value'):,.0f} (PY) to {t.get('cy_value'):,.0f} (CY) representing a +{t.get('growth_pct')}% growth."
            
        return f"Year-over-Year ({m_label}) Analysis:\n- Previous Year (PY): {py_tot:,.0f}\n- Current Year (CY): {cy_tot:,.0f}\n- Net Difference: {'+' if diff >= 0 else ''}{diff:,.0f}\n- Overall Growth: {growth}%.{top_str}"

    def query_dimension_leaderboard(self, dimension: str, metric: str = "leads", limit: int = 5) -> str:
        data = get_dimension_breakdown(self.dataset_id, dimension, limit)
        if not data:
            return f"No breakdown data available for dimension '{dimension}' in this dataset."
            
        lines = [f"Top {len(data)} breakdown for '{dimension}':"]
        for idx, r in enumerate(data, 1):
            dim_val = r.get("dimension_value", "Unknown")
            if "cy_leads" in r:
                py_l = r.get("py_leads", 0) or 0
                cy_l = r.get("cy_leads", 0) or 0
                cy_a = r.get("cy_admission", 0) or 0
                g_pct = r.get("lead_growth_pct", 0)
                lines.append(f"{idx}. {dim_val}: {cy_l:,.0f} CY Leads (PY: {py_l:,.0f}, Growth: {g_pct}%, CY Admissions: {cy_a:,.0f})")
            else:
                l_cnt = r.get("leads", 0) or 0
                a_cnt = r.get("admissions", 0) or 0
                conv = r.get("conversion_rate_pct", 0) or 0
                lines.append(f"{idx}. {dim_val}: {l_cnt:,.0f} Leads, {a_cnt:,.0f} Admissions ({conv}% conversion)")
                
        return "\n".join(lines)

    def query_ml_and_shap(self) -> str:
        ml = train_and_evaluate_models(self.dataset_id)
        if ml.get("status") == "error":
            return f"ML Status: {ml.get('message')}"
            
        task = ml.get("task", "Predictive Modeling")
        best = ml.get("best_model", "XGBoost")
        prob_type = ml.get("problem_type", "Classification")
        res = ml.get("model_results", {}).get(best, {})
        shaps = ml.get("shap_feature_importance", [])
        
        top_shap_str = ""
        if shaps:
            top_shap_str = " Top key impact drivers identified by SHAP values: " + ", ".join([f"{s['feature']} ({(s['importance']*100):.1f}%)" for s in shaps[:3]])
            
        if prob_type == "Regression":
            return f"Automated ML Pipeline:\n- Problem Type: {prob_type}\n- Task: {task}\n- Best Performing Algorithm: {best} (R² Score = {res.get('r2_score')}, RMSE = {res.get('rmse')}).{top_shap_str}"
        else:
            return f"Automated ML Pipeline:\n- Problem Type: {prob_type}\n- Task: {task}\n- Best Performing Algorithm: {best} (Accuracy: {res.get('accuracy')}, F1 Score: {res.get('f1_score')}, ROC-AUC: {res.get('roc_auc')}).{top_shap_str}"
