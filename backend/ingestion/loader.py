import os
import uuid
import pandas as pd
from backend.database import db_manager
from backend.ingestion.schema import infer_column_types

def process_uploaded_file(file_path: str, original_filename: str) -> dict:
    dataset_id = str(uuid.uuid4())
    file_size = os.path.getsize(file_path)
    file_ext = os.path.splitext(original_filename)[1].lower()
    
    # 1. Register with DuckDB (converts to data.parquet asynchronously)
    meta = db_manager.register_dataset(dataset_id, file_path, original_filename, file_size, file_ext)
    table_name = meta["table_name"]
    
    # 2. Get 1000-row sample for schema inference
    sample_df = db_manager.query(f"SELECT * FROM {table_name} LIMIT 1000")
    schema_info = infer_column_types(sample_df, meta["row_count"])
    
    meta["schema"] = schema_info
    db_manager.update_metadata(dataset_id, meta)
    return meta
