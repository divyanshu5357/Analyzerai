import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from typing import Tuple, Dict, Any, List
from backend.database import db_manager

def prepare_ml_dataset(dataset_id: str, target_col: str, max_rows: int = 50000) -> Tuple[pd.DataFrame, pd.Series, List[str], Dict[str, LabelEncoder]]:
    table_name = f"cleaned_ds_{dataset_id.replace('-', '_')}"
    tables = db_manager.query("SHOW TABLES")['name'].tolist()
    if table_name not in tables:
        table_name = db_manager.get_table_name(dataset_id)
        
    cols = db_manager.query(f"DESCRIBE SELECT * FROM {table_name}")['column_name'].tolist()
    
    # Exclude high cardinality identifiers and target-leakage outcome fields
    excluded = ['name', 'emailid', 'userid', 'enquiryid', 'admission date', 'online prospectus payment on', 'admission status', 'is_admitted']
    
    feature_cols = []
    for c in cols:
        c_lower = c.lower()
        if c == target_col:
            continue
        if any(ex in c_lower for ex in excluded):
            continue
        feature_cols.append(c)
        
    # Sample up to max_rows safely for fast model training
    select_cols = ', '.join([f'"{c}"' for c in feature_cols + [target_col]])
    df = db_manager.query(f"SELECT {select_cols} FROM {table_name} USING SAMPLE {max_rows}")
    df = df.dropna(subset=[target_col]).copy()
    
    encoders = {}
    X = pd.DataFrame()
    y = df[target_col].astype(int) if pd.api.types.is_numeric_dtype(df[target_col]) else LabelEncoder().fit_transform(df[target_col].astype(str))
    
    for c in feature_cols:
        s = df[c].fillna("Unknown").astype(str)
        le = LabelEncoder()
        X[c] = le.fit_transform(s)
        encoders[c] = le
        
    return X, pd.Series(y), feature_cols, encoders
