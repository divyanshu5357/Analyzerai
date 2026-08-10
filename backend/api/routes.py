import os
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, Dict, Any, List

from backend.database import db_manager
from backend.ingestion.loader import process_uploaded_file
from backend.profiling.profiler import profile_dataset
from backend.cleaning.cleaner import clean_and_derive_features
from backend.analytics.analytics import get_dimension_breakdown, get_time_trends
from backend.analytics.funnel import get_lead_funnel
from backend.analytics.insights import generate_automated_insights
from backend.comparisons.comparison_engine import get_recommended_comparisons, execute_comparison
from backend.ml.training import train_and_evaluate_models
from backend.ai.assistant import process_user_query

router = APIRouter()

TEMP_UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "storage", "temp_uploads")
os.makedirs(TEMP_UPLOAD_DIR, exist_ok=True)

class AIQueryRequest(BaseModel):
    query: str
    active_context: Optional[Dict[str, Any]] = None

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        temp_path = os.path.join(TEMP_UPLOAD_DIR, file.filename)
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        meta = process_uploaded_file(temp_path, file.filename)
        clean_and_derive_features(meta["dataset_id"])
        return meta
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/dataset/{dataset_id}/profile")
async def get_profile(dataset_id: str):
    try:
        return profile_dataset(dataset_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/dataset/{dataset_id}/quality")
async def get_quality(dataset_id: str):
    try:
        return clean_and_derive_features(dataset_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/dataset/{dataset_id}/data")
async def get_grid_data(
    dataset_id: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    search: Optional[str] = None,
    filter_col: Optional[str] = None,
    filter_val: Optional[str] = None
):
    try:
        table_name = f"cleaned_ds_{dataset_id.replace('-', '_')}"
        tables = db_manager.query("SHOW TABLES")['name'].tolist()
        if table_name not in tables:
            table_name = db_manager.get_table_name(dataset_id)
            
        cols = db_manager.query(f"DESCRIBE SELECT * FROM {table_name}")['column_name'].tolist()
        
        where_clauses = []
        if search:
            search_likes = [f"LOWER(CAST(\"{c}\" AS VARCHAR)) LIKE '%{search.lower().strip()}%'" for c in cols[:8]]
            where_clauses.append(f"({' OR '.join(search_likes)})")
            
        if filter_col and filter_val and filter_col in cols:
            where_clauses.append(f"LOWER(CAST(\"{filter_col}\" AS VARCHAR)) = '{filter_val.lower().strip()}'")
            
        where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""
        
        total_count = db_manager.query(f"SELECT COUNT(*) FROM {table_name} {where_sql}").iloc[0, 0]
        offset = (page - 1) * page_size
        
        df = db_manager.query(f"SELECT * FROM {table_name} {where_sql} LIMIT {page_size} OFFSET {offset}")
        
        return {
            "dataset_id": dataset_id,
            "page": page,
            "page_size": page_size,
            "total_count": int(total_count),
            "total_pages": (int(total_count) + page_size - 1) // page_size,
            "columns": cols,
            "rows": df.fillna("").to_dict(orient="records")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/dataset/{dataset_id}/analytics")
async def get_analytics(dataset_id: str):
    try:
        funnel = get_lead_funnel(dataset_id)
        insights = generate_automated_insights(dataset_id)
        trends = get_time_trends(dataset_id)
        
        state_breakdown = get_dimension_breakdown(dataset_id, "State", limit=10)
        if not state_breakdown:
            state_breakdown = get_dimension_breakdown(dataset_id, "State Group", limit=10)
        if not state_breakdown:
            state_breakdown = get_dimension_breakdown(dataset_id, "Campus Name", limit=10)
            
        source_breakdown = get_dimension_breakdown(dataset_id, "MainSource", limit=10)
        if not source_breakdown:
            source_breakdown = get_dimension_breakdown(dataset_id, "MSSourcebi", limit=10)
        if not source_breakdown:
            source_breakdown = get_dimension_breakdown(dataset_id, "Source Cluster", limit=10)
            
        program_breakdown = get_dimension_breakdown(dataset_id, "ProgramName", limit=10)
        if not program_breakdown:
            program_breakdown = get_dimension_breakdown(dataset_id, "Program Name (Short)", limit=10)
        if not program_breakdown:
            program_breakdown = get_dimension_breakdown(dataset_id, "Cluster", limit=10)
            
        return {
            "funnel": funnel,
            "insights": insights,
            "time_trends": trends,
            "state_breakdown": state_breakdown,
            "source_breakdown": source_breakdown,
            "program_breakdown": program_breakdown
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/dataset/{dataset_id}/dimension/{dimension}")
async def get_dimension(dataset_id: str, dimension: str, limit: int = Query(20, ge=1, le=100)):
    try:
        return get_dimension_breakdown(dataset_id, dimension, limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/dataset/{dataset_id}/comparisons")
async def get_comparisons(dataset_id: str):
    try:
        return get_recommended_comparisons(dataset_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/dataset/{dataset_id}/comparison/{dimension}")
async def run_comparison_endpoint(dataset_id: str, dimension: str):
    try:
        return execute_comparison(dataset_id, dimension)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/dataset/{dataset_id}/ml")
async def get_ml(dataset_id: str):
    try:
        return train_and_evaluate_models(dataset_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/dataset/{dataset_id}/assistant")
async def query_assistant(dataset_id: str, req: AIQueryRequest):
    try:
        return process_user_query(dataset_id, req.query, req.active_context)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
