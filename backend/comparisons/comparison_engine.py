import duckdb
import pandas as pd
import numpy as np
from typing import Dict, Any, List
from backend.database import db_manager
from backend.analytics.analytics import get_dimension_breakdown

RECOMMENDED_COMPARISONS_RULES = [
    {"id": "py_vs_cy_leads", "dim": "Cluster", "target_dim": "Cluster", "metric_type": "yoy_leads", "title": "PY Leads vs CY Leads Comparison", "description": "Year-over-year lead volume comparison (Previous Year vs Current Year)"},
    {"id": "py_vs_cy_cucet", "dim": "Cluster", "target_dim": "Cluster", "metric_type": "yoy_cucet", "title": "PY CUCET vs CY CUCET Comparison", "description": "Year-over-year CUCET metric comparison (Previous Year vs Current Year)"},
    {"id": "state_vs_admissions", "dim": "State", "target_dim": "State", "title": "State vs Admissions & Conversion", "description": "Geographic performance analysis across states"},
    {"id": "source_vs_conversion", "dim": "MainSource", "target_dim": "MainSource", "title": "Marketing Channel vs Conversion", "description": "Lead acquisition channel conversion efficiency"},
    {"id": "program_vs_admissions", "dim": "ProgramName", "target_dim": "ProgramName", "title": "Academic Program Demand & Conversion", "description": "Enquiry & admission volume by academic program"},
    {"id": "batch_vs_admissions", "dim": "Calling Batch", "target_dim": "Calling Batch", "title": "Calling Batch vs Admission Rate", "description": "Outreach batch performance analysis"},
    {"id": "campus_vs_leads", "dim": "Campus Name", "target_dim": "Campus Name", "title": "Campus vs Lead & Admission Growth", "description": "Year-over-year campus performance comparison"},
    {"id": "cluster_vs_admissions", "dim": "Cluster", "target_dim": "Cluster", "title": "Academic Cluster Performance", "description": "Cluster level YoY lead and admission metrics"},
    {"id": "owner_vs_admissions", "dim": "Owner", "target_dim": "Owner", "title": "Counsellor / Owner Performance", "description": "Individual owner lead conversion efficiency"}
]

def resolve_best_column(cols: List[str], target_name: str) -> str:
    col_map = {c.lower(): c for c in cols}
    target_lower = target_name.lower().strip()
    
    if target_lower in col_map:
        return col_map[target_lower]
        
    aliases = {
        "state": ["state group", "campus name", "district", "city"],
        "mainsource": ["mssourcebi", "source cluster", "source", "lead type"],
        "programname": ["program name (short)", "cluster", "program code"],
        "calling batch": ["owner", "lead type", "cluster"],
        "campus name": ["campus name", "cluster", "state group"],
        "cluster": ["cluster", "program name (short)"],
        "owner": ["owner", "calling batch"]
    }
    
    for alias in aliases.get(target_lower, []):
        if alias in col_map:
            return col_map[alias]
            
    for c_lower, c_orig in col_map.items():
        if target_lower in c_lower or c_lower in target_lower:
            return c_orig
            
    return cols[0] if cols else target_name

def get_recommended_comparisons(dataset_id: str) -> List[Dict[str, Any]]:
    table_name = db_manager.get_table_name(dataset_id)
    cols = db_manager.query(f"DESCRIBE SELECT * FROM {table_name}")['column_name'].tolist()
    cols_lower = [c.lower() for c in cols]
    
    valid_comparisons = []
    has_yoy = "py leads" in cols_lower and "cy leads" in cols_lower
    has_cucet = "py cucet" in cols_lower and "cy cucet" in cols_lower
    
    for rule in RECOMMENDED_COMPARISONS_RULES:
        if rule.get("metric_type") == "yoy_leads" and not has_yoy:
            continue
        if rule.get("metric_type") == "yoy_cucet" and not has_cucet:
            continue
            
        actual_col = resolve_best_column(cols, rule.get("target_dim", rule["dim"]))
        rule_copy = rule.copy()
        rule_copy["actual_col"] = actual_col
        valid_comparisons.append(rule_copy)
            
    return valid_comparisons

def execute_yoy_comparison(dataset_id: str, comparison_type: str, dimension_col: str = None) -> Dict[str, Any]:
    table_name = f"cleaned_ds_{dataset_id.replace('-', '_')}"
    tables = db_manager.query("SHOW TABLES")['name'].tolist()
    if table_name not in tables:
        table_name = db_manager.get_table_name(dataset_id)
        
    cols = db_manager.query(f"DESCRIBE SELECT * FROM {table_name}")['column_name'].tolist()
    dim = resolve_best_column(cols, dimension_col or "Cluster")
    dim_escaped = f'"{dim}"'
    
    if comparison_type == "yoy_cucet":
        py_col, cy_col = '"PY CUCET"', '"CY CUCET"'
        metric_label = "CUCET Applications"
    else:
        py_col, cy_col = '"PY Leads"', '"CY Leads"'
        metric_label = "Leads Volume"
        
    sql = f"""
        SELECT 
            COALESCE({dim_escaped}, 'Unknown') as dimension_value,
            COALESCE(SUM({py_col}), 0) as py_value,
            COALESCE(SUM({cy_col}), 0) as cy_value,
            (COALESCE(SUM({cy_col}), 0) - COALESCE(SUM({py_col}), 0)) as net_difference,
            CASE WHEN COALESCE(SUM({py_col}), 0) > 0 THEN ROUND(((SUM({cy_col}) - SUM({py_col})) / CAST(SUM({py_col}) AS DOUBLE)) * 100, 2) ELSE NULL END as growth_pct
        FROM {table_name}
        WHERE {dim_escaped} IS NOT NULL AND TRIM(CAST({dim_escaped} AS VARCHAR)) != 'Grand Total'
        GROUP BY {dim_escaped}
        ORDER BY cy_value DESC
        LIMIT 25
    """
    
    df = db_manager.query(sql)
    rows = df.to_dict(orient="records")
    
    # Sanitize NaN/None values in Python dictionary output
    cleaned_rows = []
    for r in rows:
        c_item = {}
        for k, v in r.items():
            if pd.isna(v) or v is None:
                c_item[k] = None
            else:
                c_item[k] = v
        cleaned_rows.append(c_item)
        
    total_py = sum(float(r["py_value"] or 0) for r in cleaned_rows)
    total_cy = sum(float(r["cy_value"] or 0) for r in cleaned_rows)
    diff = total_cy - total_py
    growth = round((diff / total_py) * 100, 2) if total_py > 0 else 0.0
    
    summary = f"Total {metric_label}: PY = {total_py:,.0f}, CY = {total_cy:,.0f} (Net Change: {'+' if diff >= 0 else ''}{diff:,.0f}, Growth: {growth}%)."
    
    return {
        "dataset_id": dataset_id,
        "comparison_type": comparison_type,
        "metric_label": metric_label,
        "dimension": dim,
        "total_py": total_py,
        "total_cy": total_cy,
        "net_difference": diff,
        "overall_growth_pct": growth,
        "rows": cleaned_rows,
        "summary": summary
    }

def execute_comparison(dataset_id: str, dimension_col: str, secondary_dim: str = None) -> Dict[str, Any]:
    table_name = db_manager.get_table_name(dataset_id)
    cols = db_manager.query(f"DESCRIBE SELECT * FROM {table_name}")['column_name'].tolist()
    
    rule_id_map = {
        "py_vs_cy_leads": "yoy_leads",
        "yoy_leads": "yoy_leads",
        "py_vs_cy_cucet": "yoy_cucet",
        "yoy_cucet": "yoy_cucet",
        "state_vs_admissions": "State",
        "source_vs_conversion": "MainSource",
        "program_vs_admissions": "ProgramName",
        "batch_vs_admissions": "Calling Batch",
        "campus_vs_leads": "Campus Name",
        "cluster_vs_admissions": "Cluster",
        "owner_vs_admissions": "Owner"
    }
    
    target_intent = rule_id_map.get(dimension_col.lower(), dimension_col)
    
    if target_intent == "yoy_leads":
        return execute_yoy_comparison(dataset_id, "yoy_leads", "Cluster")
    elif target_intent == "yoy_cucet":
        return execute_yoy_comparison(dataset_id, "yoy_cucet", "Cluster")
        
    actual_col = resolve_best_column(cols, target_intent)
    data = get_dimension_breakdown(dataset_id, actual_col, limit=30)
    
    data = [r for r in data if str(r.get("dimension_value")).strip() != "Grand Total"]
    
    if data and len(data) > 0:
        top_item = data[0]
        leads_val = top_item.get('leads', top_item.get('cy_leads', 0)) or 0
        summary = f"The top performing category for '{actual_col}' is '{top_item.get('dimension_value')}' with {leads_val:,.0f} volume."
    else:
        summary = f"No data found for comparison on {actual_col}."
        
    return {
        "dataset_id": dataset_id,
        "dimension": actual_col,
        "secondary_dimension": secondary_dim,
        "rows": data,
        "summary": summary
    }
