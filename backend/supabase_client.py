import os
import json
import logging
from typing import Dict, Any, Optional
from supabase import create_client, Client

logger = logging.getLogger("supabase_client")

# Initialize client lazily
_supabase_client: Optional[Client] = None

def get_supabase_client() -> Client:
    global _supabase_client
    if _supabase_client is not None:
        return _supabase_client
        
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    
    if not url or not key:
        raise RuntimeError(
            "Supabase credentials are not configured. "
            "Please ensure SUPABASE_URL and SUPABASE_KEY are defined in your environment or .env file."
        )
        
    try:
        _supabase_client = create_client(url, key)
        return _supabase_client
    except Exception as e:
        logger.error(f"Failed to initialize Supabase client: {e}")
        raise RuntimeError(f"Failed to initialize Supabase client: {e}") from e

def upload_parquet_to_supabase(dataset_id: str, local_file_path: str) -> str:
    """Uploads the local dataset parquet file to the Supabase Storage bucket 'datasets'."""
    client = get_supabase_client()
    bucket_name = "datasets"
    destination_path = f"{dataset_id}/data.parquet"
    
    try:
        # Ensure bucket exists
        try:
            client.storage.create_bucket(bucket_name)
        except Exception:
            pass
            
        # Check if file exists to remove it first (handles upsert cleanly across storage3 versions)
        try:
            client.storage.from_(bucket_name).remove([destination_path])
        except Exception:
            pass  # Ignore if it doesn't exist yet
            
        with open(local_file_path, "rb") as f:
            res = client.storage.from_(bucket_name).upload(
                path=destination_path,
                file=f,
                file_options={"x-upsert": "true", "content-type": "application/octet-stream"}
            )
        return destination_path
    except Exception as e:
        logger.error(f"Supabase Storage Upload failed for {dataset_id}: {e}")
        raise RuntimeError(f"Supabase Storage Upload failed: {e}") from e

def download_parquet_from_supabase(dataset_id: str, local_file_path: str):
    """Downloads the dataset parquet file from Supabase Storage bucket 'datasets' to local file path."""
    client = get_supabase_client()
    bucket_name = "datasets"
    storage_path = f"{dataset_id}/data.parquet"
    
    try:
        os.makedirs(os.path.dirname(local_file_path), exist_ok=True)
        res = client.storage.from_(bucket_name).download(storage_path)
        with open(local_file_path, "wb") as f:
            f.write(res)
    except Exception as e:
        logger.error(f"Supabase Storage Download failed for {dataset_id}: {e}")
        raise RuntimeError(f"Supabase Storage Download failed: {e}") from e

def upload_meta_to_supabase(dataset_id: str, meta: Dict[str, Any]) -> str:
    """Uploads the dataset metadata as meta.json to Supabase Storage."""
    client = get_supabase_client()
    bucket_name = "datasets"
    destination_path = f"{dataset_id}/meta.json"
    
    try:
        # Ensure bucket exists
        try:
            client.storage.create_bucket(bucket_name)
        except Exception:
            pass
            
        # Check if file exists to remove it first
        try:
            client.storage.from_(bucket_name).remove([destination_path])
        except Exception:
            pass
            
        json_data = json.dumps(meta, indent=2).encode("utf-8")
        
        res = client.storage.from_(bucket_name).upload(
            path=destination_path,
            file=json_data,
            file_options={"x-upsert": "true", "content-type": "application/json"}
        )
        return destination_path
    except Exception as e:
        logger.error(f"Supabase Storage meta upload failed for {dataset_id}: {e}")
        raise RuntimeError(f"Supabase Storage meta upload failed: {e}") from e

def download_meta_from_supabase(dataset_id: str) -> Optional[Dict[str, Any]]:
    """Downloads and parses the dataset metadata from meta.json in Supabase Storage."""
    client = get_supabase_client()
    bucket_name = "datasets"
    storage_path = f"{dataset_id}/meta.json"
    
    try:
        res = client.storage.from_(bucket_name).download(storage_path)
        return json.loads(res.decode("utf-8"))
    except Exception as e:
        logger.error(f"Supabase Storage meta download failed for {dataset_id}: {e}")
        return None
