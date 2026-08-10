import os
import duckdb
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional

STORAGE_DIR = os.path.join(os.path.dirname(__file__), "storage")
os.makedirs(STORAGE_DIR, exist_ok=True)

class DuckDBManager:
    def __init__(self):
        self.con = duckdb.connect(database=":memory:", read_only=False)
        self.dataset_meta: Dict[str, Dict[str, Any]] = {}
        self.loading_datasets = set()

    def get_dataset_dir(self, dataset_id: str) -> str:
        dpath = os.path.join(STORAGE_DIR, dataset_id)
        os.makedirs(dpath, exist_ok=True)
        return dpath

    def register_dataset(self, dataset_id: str, file_path: str, filename: str, file_size: int, file_ext: str):
        dpath = self.get_dataset_dir(dataset_id)
        parquet_path = os.path.join(dpath, "data.parquet")
        
        table_name = f"ds_{dataset_id.replace('-', '_')}"
        
        file_path_clean = file_path.replace('\\', '/')
        parquet_path_clean = parquet_path.replace('\\', '/')
        
        if file_ext == ".csv":
            self.con.execute(f"""
                CREATE OR REPLACE TABLE {table_name} AS 
                SELECT * FROM read_csv_auto('{file_path_clean}', ignore_errors=true, header=true)
            """)
        elif file_ext in [".xlsx", ".xls"]:
            df = pd.read_excel(file_path)
            self.con.register(f"temp_{table_name}", df)
            self.con.execute(f"CREATE OR REPLACE TABLE {table_name} AS SELECT * FROM temp_{table_name}")
        elif file_ext == ".parquet":
            self.con.execute(f"""
                CREATE OR REPLACE TABLE {table_name} AS 
                SELECT * FROM read_parquet('{file_path_clean}')
            """)
        elif file_ext == ".json":
            self.con.execute(f"""
                CREATE OR REPLACE TABLE {table_name} AS 
                SELECT * FROM read_json_auto('{file_path_clean}')
            """)
        else:
            raise ValueError(f"Unsupported file format: {file_ext}")
            
        self.con.execute(f"COPY {table_name} TO '{parquet_path_clean}' (FORMAT PARQUET)")
        
        row_count = self.con.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        col_info = self.con.execute(f"DESCRIBE SELECT * FROM {table_name}").fetchall()
        cols = [c[0] for c in col_info]
        
        self.dataset_meta[dataset_id] = {
            "dataset_id": dataset_id,
            "filename": filename,
            "file_size": file_size,
            "file_ext": file_ext,
            "row_count": row_count,
            "col_count": len(cols),
            "columns": cols,
            "table_name": table_name,
            "parquet_path": parquet_path,
            "original_path": file_path,
            "status": "ready",
            "schema": {}
        }

        # Upload parquet to Supabase if configured
        supabase_url = os.environ.get("SUPABASE_URL")
        supabase_key = os.environ.get("SUPABASE_KEY")
        if supabase_url and supabase_key:
            from backend.supabase_client import upload_parquet_to_supabase
            try:
                upload_parquet_to_supabase(dataset_id, parquet_path)
            except Exception as e:
                import logging
                logging.getLogger("database").error(f"Failed to upload parquet to Supabase: {e}")
                raise e
        
        return self.dataset_meta[dataset_id]

    def update_metadata(self, dataset_id: str, meta: dict):
        self.dataset_meta[dataset_id] = meta
        
        # Upload metadata to Supabase Storage if configured
        supabase_url = os.environ.get("SUPABASE_URL")
        supabase_key = os.environ.get("SUPABASE_KEY")
        if supabase_url and supabase_key:
            from backend.supabase_client import upload_meta_to_supabase
            try:
                upload_meta_to_supabase(dataset_id, meta)
            except Exception as e:
                import logging
                logging.getLogger("database").error(f"Failed to save metadata to Supabase: {e}")
                raise e

    def ensure_dataset_loaded(self, dataset_id: str):
        if dataset_id in self.loading_datasets:
            return
            
        table_name = f"ds_{dataset_id.replace('-', '_')}"
        cleaned_table = f"cleaned_ds_{dataset_id.replace('-', '_')}"
        
        # Check if the tables exist in the current DuckDB in-memory session
        tables = []
        try:
            tables = self.query("SHOW TABLES")['name'].tolist()
        except Exception:
            pass
            
        if table_name not in tables or cleaned_table not in tables:
            self.loading_datasets.add(dataset_id)
            try:
                dpath = self.get_dataset_dir(dataset_id)
                parquet_path = os.path.join(dpath, "data.parquet")
                
                # Fetch metadata and download parquet if using Supabase
                supabase_url = os.environ.get("SUPABASE_URL")
                supabase_key = os.environ.get("SUPABASE_KEY")
                use_supabase = bool(supabase_url and supabase_key)
                
                meta = None
                if use_supabase:
                    from backend.supabase_client import download_meta_from_supabase, download_parquet_from_supabase
                    try:
                        meta = download_meta_from_supabase(dataset_id)
                        if meta and not os.path.exists(parquet_path):
                            download_parquet_from_supabase(dataset_id, parquet_path)
                    except Exception as e:
                        import logging
                        logging.getLogger("database").error(f"Supabase loading failed: {e}")
                
                if not meta:
                    # Local fallback
                    if dataset_id in self.dataset_meta:
                        meta = self.dataset_meta[dataset_id]
                    elif os.path.exists(parquet_path):
                        parquet_path_clean = parquet_path.replace('\\', '/')
                        row_count = self.con.execute(f"SELECT COUNT(*) FROM read_parquet('{parquet_path_clean}')").fetchone()[0]
                        cols = [c[0] for c in self.con.execute(f"DESCRIBE SELECT * FROM read_parquet('{parquet_path_clean}')").fetchall()]
                        meta = {
                            "dataset_id": dataset_id,
                            "row_count": row_count,
                            "col_count": len(cols),
                            "columns": cols,
                            "table_name": table_name,
                            "parquet_path": parquet_path,
                            "status": "ready",
                            "schema": {}
                        }
                
                if not meta or not os.path.exists(parquet_path):
                    raise KeyError(f"Dataset {dataset_id} not found locally or in Supabase.")
                    
                # Load raw table
                parquet_path_clean = parquet_path.replace('\\', '/')
                self.con.execute(f"""
                    CREATE OR REPLACE TABLE {table_name} AS 
                    SELECT * FROM read_parquet('{parquet_path_clean}')
                """)
                
                self.dataset_meta[dataset_id] = meta
                
                # Re-run cleaner to recreate cleaned_ds_{dataset_id} table in memory
                try:
                    from backend.cleaning.cleaner import clean_and_derive_features
                    clean_and_derive_features(dataset_id)
                except Exception as e:
                    import logging
                    logging.getLogger("database").warning(f"Could not automatically clean dataset {dataset_id}: {e}")
            finally:
                self.loading_datasets.remove(dataset_id)

    def query(self, sql: str, params: Optional[list] = None) -> pd.DataFrame:
        if params:
            df = self.con.execute(sql, params).df()
        else:
            df = self.con.execute(sql).df()
        # Automatically replace non-JSON-compliant NaN/Infinity with None (null in JSON)
        return df.replace({np.nan: None, np.inf: None, -np.inf: None})

    def get_table_name(self, dataset_id: str) -> str:
        self.ensure_dataset_loaded(dataset_id)
        return self.dataset_meta[dataset_id]["table_name"]

db_manager = DuckDBManager()
