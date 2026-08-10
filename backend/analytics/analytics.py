import duckdb
import pandas as pd
import numpy as np
from typing import Dict, Any, List
from backend.database import db_manager

def sanitize_records(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    sanitized = []
    for r in records:
        item = {}
        for k, v in r.items():
            if pd.isna(v) or v is None:
                item[k] = None
            else:
                item[k] = v
        sanitized.append(item)
    return sanitized

def get_dimension_breakdown(dataset_id: str, dimension_col: str, limit: int = 20) -> List[Dict[str, Any]]:
    try:
        table_name = f"cleaned_ds_{dataset_id.replace('-', '_')}"
        tables = db_manager.query("SHOW TABLES")['name'].tolist()
        if table_name not in tables:
            table_name = db_manager.get_table_name(dataset_id)
            
        cols = db_manager.query(f"DESCRIBE SELECT * FROM {table_name}")['column_name'].tolist()
        col_map = {c.lower(): c for c in cols}
        
        dim_key = dimension_col.lower().strip()
        matching_col = None
        if dim_key in col_map:
            matching_col = col_map[dim_key]
        else:
            aliases = {
                "state": ["state group", "campus name", "district", "city"],
                "mainsource": ["mssourcebi", "source cluster", "source", "lead type"],
                "programname": ["program name (short)", "cluster", "program code"],
                "calling batch": ["owner", "lead type", "cluster"],
                "campus name": ["campus name", "cluster", "state group"],
                "cluster": ["cluster", "program name (short)"],
                "owner": ["owner", "calling batch"]
            }
            for alias in aliases.get(dim_key, []):
                if alias in col_map:
                    matching_col = col_map[alias]
                    break
                    
        if not matching_col:
            for c_lower, c_orig in col_map.items():
                if dim_key in c_lower or c_lower in dim_key:
                    matching_col = c_orig
                    break
                    
        if not matching_col:
            return []
            
        dim_escaped = f'"{matching_col}"'
        
        has_is_admitted = 'Is_Admitted' in cols
        has_cy_admission = 'CY Admission' in cols
        has_cy_leads = 'CY Leads' in cols
        
        if has_cy_leads and has_cy_admission:
            sql = f"""
                SELECT 
                    COALESCE({dim_escaped}, 'Unknown') as dimension_value,
                    SUM("PY Leads") as py_leads,
                    SUM("CY Leads") as cy_leads,
                    SUM("PY Admission") as py_admission,
                    SUM("CY Admission") as cy_admission,
                    CASE WHEN SUM("PY Leads") > 0 THEN ROUND(((SUM("CY Leads") - SUM("PY Leads")) / CAST(SUM("PY Leads") AS DOUBLE)) * 100, 2) ELSE NULL END as lead_growth_pct,
                    CASE WHEN SUM("PY Admission") > 0 THEN ROUND(((SUM("CY Admission") - SUM("PY Admission")) / CAST(SUM("PY Admission") AS DOUBLE)) * 100, 2) ELSE NULL END as admission_growth_pct,
                    CASE WHEN SUM("CY Leads") > 0 THEN ROUND((SUM("CY Admission") / CAST(SUM("CY Leads") AS DOUBLE)) * 100, 2) ELSE 0.0 END as conversion_rate_pct
                FROM {table_name}
                WHERE {dim_escaped} IS NOT NULL AND TRIM(CAST({dim_escaped} AS VARCHAR)) != 'Grand Total'
                GROUP BY {dim_escaped}
                ORDER BY cy_leads DESC
                LIMIT {limit}
            """
        elif has_is_admitted:
            sql = f"""
                SELECT 
                    COALESCE({dim_escaped}, 'Unknown') as dimension_value,
                    COUNT(*) as leads,
                    SUM("Is_Admitted") as admissions,
                    SUM(COALESCE("Has_Paid_Prospectus", 0)) as prospectus_payments,
                    ROUND((SUM("Is_Admitted") * 100.0 / COUNT(*)), 2) as conversion_rate_pct
                FROM {table_name}
                WHERE {dim_escaped} IS NOT NULL
                GROUP BY {dim_escaped}
                ORDER BY leads DESC
                LIMIT {limit}
            """
        else:
            sql = f"""
                SELECT 
                    COALESCE({dim_escaped}, 'Unknown') as dimension_value,
                    COUNT(*) as record_count
                FROM {table_name}
                WHERE {dim_escaped} IS NOT NULL
                GROUP BY {dim_escaped}
                ORDER BY record_count DESC
                LIMIT {limit}
            """
            
        df = db_manager.query(sql)
        records = df.to_dict(orient="records")
        return sanitize_records(records)
    except Exception as e:
        print(f"Error in get_dimension_breakdown for {dimension_col}:", e)
        return []

def get_time_trends(dataset_id: str) -> List[Dict[str, Any]]:
    try:
        table_name = f"cleaned_ds_{dataset_id.replace('-', '_')}"
        tables = db_manager.query("SHOW TABLES")['name'].tolist()
        if table_name not in tables:
            table_name = db_manager.get_table_name(dataset_id)
            
        cols = db_manager.query(f"DESCRIBE SELECT * FROM {table_name}")['column_name'].tolist()
        col_map = {c.lower(): c for c in cols}
        
        date_col = col_map.get("enquiry date", None)
        if not date_col:
            return []
            
        date_escaped = f'"{date_col}"'
        has_is_admitted = 'Is_Admitted' in cols
        
        adm_select = "SUM(\"Is_Admitted\") as admissions," if has_is_admitted else ""
        
        sql = f"""
            SELECT 
                STRFTIME(TRY_CAST({date_escaped} AS DATE), '%Y-%m') as month,
                COUNT(*) as leads,
                {adm_select}
                ROUND((SUM(CASE WHEN "Is_Admitted"=1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*)), 2) as conversion_pct
            FROM {table_name}
            WHERE TRY_CAST({date_escaped} AS DATE) IS NOT NULL
            GROUP BY month
            ORDER BY month ASC
        """
        df = db_manager.query(sql)
        records = df.to_dict(orient="records")
        return sanitize_records(records)
    except Exception as e:
        print("Error in get_time_trends:", e)
        return []
