import re
import pandas as pd
from typing import Dict, Any, List

def infer_column_types(df_sample: pd.DataFrame, total_rows: int) -> Dict[str, Dict[str, Any]]:
    schema_info = {}
    
    for col in df_sample.columns:
        s = df_sample[col]
        col_lower = str(col).lower().strip()
        n_unique = s.nunique(dropna=True)
        unique_ratio = n_unique / max(1, total_rows)
        dtype_str = str(s.dtype)
        
        # Determine logical data type
        logical_type = "String"
        if pd.api.types.is_numeric_dtype(s):
            if pd.api.types.is_integer_dtype(s):
                logical_type = "Integer"
            else:
                logical_type = "Float"
        elif pd.api.types.is_datetime64_any_dtype(s):
            logical_type = "Datetime"
        else:
            # Check for date string pattern or percentage pattern
            sample_non_nulls = s.dropna().astype(str).head(50).tolist()
            if sample_non_nulls:
                if any('%' in val for val in sample_non_nulls):
                    logical_type = "Percentage"
                elif any(re.search(r'\d{1,2}-[A-Za-z]{3}-\d{2,4}', val) or re.search(r'\d{4}-\d{2}-\d{2}', val) for val in sample_non_nulls):
                    logical_type = "Date"
                    
        # Semantic Classification
        semantic_role = "General Dimension"
        
        # High-cardinality identifier check
        if unique_ratio > 0.4 or any(kw in col_lower for kw in ['id', 'email', 'name']) and unique_ratio > 0.05:
            if not any(kw in col_lower for kw in ['campus', 'program', 'state', 'batch', 'source', 'cluster', 'owner']):
                semantic_role = "Identifier"
                
        if any(kw in col_lower for kw in ['state', 'city', 'district', 'country', 'campus', 'region']):
            semantic_role = "Geography"
        elif any(kw in col_lower for kw in ['source', 'lead type', 'mssourcebi']):
            semantic_role = "Marketing Dimension"
        elif any(kw in col_lower for kw in ['program', 'cluster', 'course']):
            semantic_role = "Academic Dimension"
        elif any(kw in col_lower for kw in ['date', 'payment on']):
            semantic_role = "Date / Timeline"
        elif any(kw in col_lower for kw in ['owner', 'counsellor', 'staff', 'batch']):
            semantic_role = "Staff / Operations"
        elif any(kw in col_lower for kw in ['lead', 'admission', 'cucet', 'penetration', 'rate', 'count', 'growth', 'py', 'cy']):
            if logical_type in ["Integer", "Float", "Percentage"]:
                semantic_role = "Business Metric"
                
        is_high_cardinality = (semantic_role == "Identifier") or (n_unique > 5000 and logical_type == "String")
        
        schema_info[col] = {
            "name": col,
            "pandas_dtype": dtype_str,
            "logical_type": logical_type,
            "semantic_role": semantic_role,
            "is_identifier": (semantic_role == "Identifier"),
            "is_high_cardinality": is_high_cardinality,
            "cardinality": n_unique,
            "missing_count": int(s.isnull().sum())
        }
        
    return schema_info
