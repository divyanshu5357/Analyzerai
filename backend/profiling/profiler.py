import duckdb
import pandas as pd
from typing import Dict, Any
from backend.database import db_manager

def profile_dataset(dataset_id: str) -> Dict[str, Any]:
    table_name = db_manager.get_table_name(dataset_id)
    total_rows = db_manager.query(f"SELECT COUNT(*) FROM {table_name}").iloc[0, 0]
    
    col_info = db_manager.query(f"DESCRIBE SELECT * FROM {table_name}")
    columns = col_info['column_name'].tolist()
    
    dataset_stats = {
        "dataset_id": dataset_id,
        "total_rows": int(total_rows),
        "total_columns": len(columns),
        "columns": columns,
        "numerical_count": 0,
        "categorical_count": 0,
        "date_count": 0,
        "identifier_count": 0,
        "missing_cells": 0,
        "column_profiles": {}
    }
    
    total_cells = total_rows * len(columns)
    total_missing = 0
    
    for col in columns:
        col_escaped = f'"{col}"'
        null_cnt = db_manager.query(f"SELECT COUNT(*) FROM {table_name} WHERE {col_escaped} IS NULL").iloc[0, 0]
        distinct_cnt = db_manager.query(f"SELECT COUNT(DISTINCT {col_escaped}) FROM {table_name}").iloc[0, 0]
        
        null_pct = round((null_cnt / max(1, total_rows)) * 100, 2)
        total_missing += null_cnt
        
        # Check column dtype in DuckDB
        dtype = col_info.loc[col_info['column_name'] == col, 'column_type'].values[0].upper()
        
        c_prof = {
            "name": col,
            "duckdb_dtype": dtype,
            "null_count": int(null_cnt),
            "null_pct": float(null_pct),
            "distinct_count": int(distinct_cnt),
            "is_identifier": False
        }
        
        # Numerical profiling
        if any(t in dtype for t in ["INT", "FLOAT", "DOUBLE", "DECIMAL", "HUGEINT"]):
            dataset_stats["numerical_count"] += 1
            num_stats = db_manager.query(f"""
                SELECT 
                    MIN({col_escaped}) as min_val,
                    MAX({col_escaped}) as max_val,
                    AVG({col_escaped}) as mean_val,
                    MEDIAN({col_escaped}) as median_val,
                    STDDEV({col_escaped}) as std_val,
                    QUANTILE_CONT({col_escaped}, 0.25) as q25,
                    QUANTILE_CONT({col_escaped}, 0.75) as q75
                FROM {table_name}
            """).iloc[0].to_dict()
            
            iqr = (num_stats['q75'] or 0) - (num_stats['q25'] or 0)
            lower_bound = (num_stats['q25'] or 0) - 1.5 * iqr
            upper_bound = (num_stats['q75'] or 0) + 1.5 * iqr
            
            outlier_cnt = db_manager.query(f"""
                SELECT COUNT(*) FROM {table_name}
                WHERE {col_escaped} < {lower_bound} OR {col_escaped} > {upper_bound}
            """).iloc[0, 0]
            
            c_prof.update({
                "type": "Numerical",
                "min": float(num_stats['min_val']) if num_stats['min_val'] is not None else None,
                "max": float(num_stats['max_val']) if num_stats['max_val'] is not None else None,
                "mean": round(float(num_stats['mean_val']), 2) if num_stats['mean_val'] is not None else None,
                "median": round(float(num_stats['median_val']), 2) if num_stats['median_val'] is not None else None,
                "std": round(float(num_stats['std_val']), 2) if num_stats['std_val'] is not None else None,
                "q25": round(float(num_stats['q25']), 2) if num_stats['q25'] is not None else None,
                "q75": round(float(num_stats['q75']), 2) if num_stats['q75'] is not None else None,
                "iqr": round(float(iqr), 2) if iqr is not None else None,
                "outlier_count": int(outlier_cnt)
            })
            
        elif any(t in dtype for t in ["DATE", "TIMESTAMP", "TIME"]):
            dataset_stats["date_count"] += 1
            date_stats = db_manager.query(f"""
                SELECT MIN({col_escaped}) as min_date, MAX({col_escaped}) as max_date FROM {table_name}
            """).iloc[0].to_dict()
            c_prof.update({
                "type": "Date",
                "min_date": str(date_stats['min_date']),
                "max_date": str(date_stats['max_date'])
            })
        else:
            # Categorical or Identifier
            col_lower = col.lower()
            if distinct_cnt / max(1, total_rows) > 0.4 or (distinct_cnt > 10000 and any(kw in col_lower for kw in ['id', 'email', 'name'])):
                c_prof["is_identifier"] = True
                dataset_stats["identifier_count"] += 1
                c_prof["type"] = "Identifier"
            else:
                dataset_stats["categorical_count"] += 1
                c_prof["type"] = "Categorical"
                
            # Get top 5 frequent values
            top_vals = db_manager.query(f"""
                SELECT {col_escaped} as val, COUNT(*) as cnt
                FROM {table_name}
                WHERE {col_escaped} IS NOT NULL
                GROUP BY {col_escaped}
                ORDER BY cnt DESC
                LIMIT 5
            """).to_dict(orient="records")
            
            c_prof["top_values"] = [{"value": str(r["val"]), "count": int(r["cnt"])} for r in top_vals]
            
        dataset_stats["column_profiles"][col] = c_prof

    dataset_stats["missing_cells"] = int(total_missing)
    dataset_stats["missing_pct"] = round((total_missing / max(1, total_cells)) * 100, 2)
    return dataset_stats
