import duckdb
import pandas as pd
from typing import Dict, Any
from backend.database import db_manager

def clean_and_derive_features(dataset_id: str) -> Dict[str, Any]:
    table_name = db_manager.get_table_name(dataset_id)
    total_rows = db_manager.query(f"SELECT COUNT(*) FROM {table_name}").iloc[0, 0]
    
    col_info = db_manager.query(f"DESCRIBE SELECT * FROM {table_name}")
    columns = col_info['column_name'].tolist()
    
    cleaned_table = f"cleaned_{table_name}"
    
    # 1. Build cleaning & derived transformation SQL
    select_exprs = []
    derived_cols = []
    has_admission_date = False
    
    for col in columns:
        col_lower = col.lower().strip()
        col_escaped = f'"{col}"'
        
        if "admission date" in col_lower:
            has_admission_date = True
            select_exprs.append(f"{col_escaped}")
        elif any(kw in col_lower for kw in ['state', 'city', 'district', 'source', 'program', 'campus', 'cluster', 'batch', 'owner']):
            # Trim whitespace and standardize capitalization for categorical string fields
            select_exprs.append(f"TRIM({col_escaped}) AS {col_escaped}")
        else:
            select_exprs.append(col_escaped)
            
    # Derive binary outcome 'Admission Status' if 'Admission Date' exists
    if has_admission_date:
        select_exprs.append("CASE WHEN \"Admission Date\" IS NOT NULL AND TRIM(CAST(\"Admission Date\" AS VARCHAR)) != '' THEN 'Admitted' ELSE 'Not Admitted' END AS \"Admission Status\"")
        select_exprs.append("CASE WHEN \"Admission Date\" IS NOT NULL AND TRIM(CAST(\"Admission Date\" AS VARCHAR)) != '' THEN 1 ELSE 0 END AS \"Is_Admitted\"")
        derived_cols.extend(["Admission Status", "Is_Admitted"])
        
    # Check for Prospectus Payment
    if "online prospectus payment on" in [c.lower() for c in columns]:
        select_exprs.append("CASE WHEN \"Online Prospectus Payment On\" IS NOT NULL AND TRIM(CAST(\"Online Prospectus Payment On\" AS VARCHAR)) != '' THEN 1 ELSE 0 END AS \"Has_Paid_Prospectus\"")
        derived_cols.append("Has_Paid_Prospectus")

    sql = f"CREATE OR REPLACE TABLE {cleaned_table} AS SELECT {', '.join(select_exprs)} FROM {table_name}"
    db_manager.query(sql)
    
    # Calculate Data Quality Score
    # Score starts at 100
    score = 100
    quality_issues = []
    
    # Total missing check across non-outcome columns
    for col in columns:
        col_lower = col.lower()
        if "admission date" in col_lower or "prospectus" in col_lower:
            # Missing values in event outcome columns are valid business states (Not Admitted / Not Paid), NOT data corruption!
            continue
            
        col_escaped = f'"{col}"'
        null_cnt = db_manager.query(f"SELECT COUNT(*) FROM {cleaned_table} WHERE {col_escaped} IS NULL").iloc[0, 0]
        null_pct = (null_cnt / max(1, total_rows)) * 100
        
        if null_pct > 20:
            score -= 5
            quality_issues.append(f"High missingness in {col} ({null_pct:.1f}%)")
        elif null_pct > 5:
            score -= 2
            quality_issues.append(f"Moderate missingness in {col} ({null_pct:.1f}%)")
            
    score = max(50, min(100, score))
    
    return {
        "dataset_id": dataset_id,
        "cleaned_table": cleaned_table,
        "quality_score": score,
        "quality_issues": quality_issues,
        "derived_columns": derived_cols,
        "note": "Missing Admission Date and Prospectus Payment are interpreted as non-conversion events rather than data quality errors."
    }
