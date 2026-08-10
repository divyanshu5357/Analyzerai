import pandas as pd
from typing import Dict, Any, Optional
from backend.database import db_manager

def detect_ml_target(dataset_id: str) -> Dict[str, Any]:
    table_name = f"cleaned_ds_{dataset_id.replace('-', '_')}"
    tables = db_manager.query("SHOW TABLES")['name'].tolist()
    if table_name not in tables:
        table_name = db_manager.get_table_name(dataset_id)
        
    cols = db_manager.query(f"DESCRIBE SELECT * FROM {table_name}")['column_name'].tolist()
    cols_map = {c.lower(): c for c in cols}
    
    # Priority Target 1: Derived 'Is_Admitted' or 'Admission Status'
    if "is_admitted" in cols_map:
        return {
            "target_col": cols_map["is_admitted"],
            "problem_type": "Classification",
            "task_description": "Admission Prediction (Predict whether a lead will be admitted)",
            "positive_label": 1
        }
    elif "cy admission" in cols_map:
        return {
            "target_col": cols_map["cy admission"],
            "problem_type": "Regression",
            "task_description": "Current Year Admission Count Prediction",
            "positive_label": None
        }
    elif "cy leads" in cols_map:
        return {
            "target_col": cols_map["cy leads"],
            "problem_type": "Regression",
            "task_description": "Current Year Lead Volume Prediction",
            "positive_label": None
        }
    else:
        for c in cols:
            cnt = db_manager.query(f"SELECT COUNT(DISTINCT \"{c}\") FROM {table_name}").iloc[0, 0]
            if 2 <= cnt <= 10 and not any(kw in c.lower() for kw in ['id', 'email', 'name']):
                return {
                    "target_col": c,
                    "problem_type": "Classification",
                    "task_description": f"Predictive Classification on target '{c}'",
                    "positive_label": None
                }
                
    return {
        "target_col": None,
        "problem_type": "Clustering",
        "task_description": "Unsupervised Clustering & Profiling",
        "positive_label": None
    }
