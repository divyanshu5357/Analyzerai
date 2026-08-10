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

    def get_dataset_dir(self, dataset_id: str) -> str:
        dpath = os.path.join(STORAGE_DIR, dataset_id)
        os.makedirs(dpath, exist_ok=True)
        return dpath

    def register_dataset(self, dataset_id: str, file_path: str, filename: str, file_size: int, file_ext: str):
        dpath = self.get_dataset_dir(dataset_id)
        parquet_path = os.path.join(dpath, "data.parquet")
        
        table_name = f"ds_{dataset_id.replace('-', '_')}"
        
        if file_ext == ".csv":
            self.con.execute(f"""
                CREATE OR REPLACE TABLE {table_name} AS 
                SELECT * FROM read_csv_auto('{file_path.replace('\\', '/')}', ignore_errors=true, header=true)
            """)
        elif file_ext in [".xlsx", ".xls"]:
            df = pd.read_excel(file_path)
            self.con.register(f"temp_{table_name}", df)
            self.con.execute(f"CREATE OR REPLACE TABLE {table_name} AS SELECT * FROM temp_{table_name}")
        elif file_ext == ".parquet":
            self.con.execute(f"""
                CREATE OR REPLACE TABLE {table_name} AS 
                SELECT * FROM read_parquet('{file_path.replace('\\', '/')}')
            """)
        elif file_ext == ".json":
            self.con.execute(f"""
                CREATE OR REPLACE TABLE {table_name} AS 
                SELECT * FROM read_json_auto('{file_path.replace('\\', '/')}')
            """)
        else:
            raise ValueError(f"Unsupported file format: {file_ext}")
            
        self.con.execute(f"COPY {table_name} TO '{parquet_path.replace('\\', '/')}' (FORMAT PARQUET)")
        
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
            "status": "ready"
        }
        return self.dataset_meta[dataset_id]

    def query(self, sql: str, params: Optional[list] = None) -> pd.DataFrame:
        if params:
            df = self.con.execute(sql, params).df()
        else:
            df = self.con.execute(sql).df()
        # Automatically replace non-JSON-compliant NaN/Infinity with None (null in JSON)
        return df.replace({np.nan: None, np.inf: None, -np.inf: None})

    def get_table_name(self, dataset_id: str) -> str:
        if dataset_id not in self.dataset_meta:
            dpath = self.get_dataset_dir(dataset_id)
            parquet_path = os.path.join(dpath, "data.parquet")
            if os.path.exists(parquet_path):
                table_name = f"ds_{dataset_id.replace('-', '_')}"
                self.con.execute(f"""
                    CREATE OR REPLACE TABLE {table_name} AS 
                    SELECT * FROM read_parquet('{parquet_path.replace('\\', '/')}')
                """)
                row_count = self.con.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
                cols = [c[0] for c in self.con.execute(f"DESCRIBE SELECT * FROM {table_name}").fetchall()]
                self.dataset_meta[dataset_id] = {
                    "dataset_id": dataset_id,
                    "row_count": row_count,
                    "col_count": len(cols),
                    "columns": cols,
                    "table_name": table_name,
                    "parquet_path": parquet_path
                }
            else:
                raise KeyError(f"Dataset {dataset_id} not found in database manager.")
        return self.dataset_meta[dataset_id]["table_name"]

db_manager = DuckDBManager()
