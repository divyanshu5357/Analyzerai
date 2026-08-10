from typing import Dict, Any
from backend.ai.tools import AIToolExecutor

def process_user_query(dataset_id: str, query: str, active_context: Dict[str, Any] = None) -> Dict[str, Any]:
    executor = AIToolExecutor(dataset_id)
    q = query.lower().strip()
    
    # 1. Year-over-Year (YoY) & PY vs CY queries
    if any(kw in q for kw in ['py', 'cy', 'previous year', 'current year', 'yoy', 'growth', 'growth rate', 'compare leads', 'py_leads', 'cy_leads']):
        if 'cucet' in q:
            ans = executor.query_yoy(metric="cucet", dimension="Cluster")
        elif 'campus' in q:
            ans = executor.query_yoy(metric="leads", dimension="Campus Name")
        elif 'state' in q:
            ans = executor.query_yoy(metric="leads", dimension="State Group")
        elif 'owner' in q or 'counsellor' in q:
            ans = executor.query_yoy(metric="leads", dimension="Owner")
        elif 'program' in q:
            ans = executor.query_yoy(metric="leads", dimension="Program Name (Short)")
        else:
            ans = executor.query_yoy(metric="leads", dimension="Cluster")
            
    # 2. State & Geography queries
    elif any(kw in q for kw in ['state', 'city', 'district', 'region', 'geography']):
        ans = executor.query_dimension_leaderboard("State", limit=5)
        if "No breakdown" in ans or "Unknown" in ans:
            ans = executor.query_dimension_leaderboard("State Group", limit=5)
            
    # 3. Source & Channel queries
    elif any(kw in q for kw in ['source', 'channel', 'acquisition', 'mainsource', 'mssourcebi']):
        ans = executor.query_dimension_leaderboard("MainSource", limit=5)
        if "No breakdown" in ans or "Unknown" in ans:
            ans = executor.query_dimension_leaderboard("MSSourcebi", limit=5)
            
    # 4. Program & Academic queries
    elif any(kw in q for kw in ['program', 'course', 'academic', 'cluster', 'degree']):
        ans = executor.query_dimension_leaderboard("ProgramName", limit=5)
        if "No breakdown" in ans or "Unknown" in ans:
            ans = executor.query_dimension_leaderboard("Program Name (Short)", limit=5)
        if "No breakdown" in ans or "Unknown" in ans:
            ans = executor.query_dimension_leaderboard("Cluster", limit=5)
            
    # 5. Campus queries
    elif any(kw in q for kw in ['campus', 'university', 'location']):
        ans = executor.query_dimension_leaderboard("Campus Name", limit=5)
        
    # 6. Counsellor / Owner / Batch queries
    elif any(kw in q for kw in ['owner', 'counsellor', 'batch', 'staff', 'caller']):
        ans = executor.query_dimension_leaderboard("Owner", limit=5)
        if "No breakdown" in ans or "Unknown" in ans:
            ans = executor.query_dimension_leaderboard("Calling Batch", limit=5)
            
    # 7. Funnel & Admission Conversion queries
    elif any(kw in q for kw in ['funnel', 'conversion', 'admission', 'payment', 'prospectus', 'rate']):
        funnel = executor.get_funnel_summary()
        ans = f"Lead Conversion Funnel Analysis:\n- Total Enquiries: {funnel['total_leads']:,}\n- Payments / CUCET Applications: {funnel['prospectus_payments']:,} ({funnel['payment_rate_pct']}% payment rate)\n- Confirmed Admissions: {funnel['admissions']:,}\n- Overall Conversion Rate: {funnel['admission_rate_pct']}%\n- Payment-to-Admission Rate: {funnel['payment_to_admission_rate_pct']}%"
        
    # 8. Machine Learning & SHAP queries
    elif any(kw in q for kw in ['ml', 'machine learning', 'predict', 'model', 'shap', 'feature', 'xgboost', 'accuracy', 'f1', 'importance']):
        ans = executor.query_ml_and_shap()
        
    # 9. Dataset Summary / General queries
    else:
        prof = executor.get_dataset_summary()
        ans = f"Dataset Overview:\n- Total Records: {prof['total_rows']:,}\n- Total Columns: {prof['total_columns']}\n- Missing Cells: {prof['missing_pct']}% ({prof['missing_cells']:,} missing cells)\n- Numerical Columns: {prof['numerical_count']}\n- Categorical Columns: {prof['categorical_count']}\n\nYou can ask me specific questions such as:\n• 'Compare PY leads vs CY leads'\n• 'What is the CUCET YoY growth?'\n• 'Which state generated the highest volume?'\n• 'What are the top acquisition channels?'\n• 'Show me ML predictions and SHAP feature importances'"
        
    return {
        "dataset_id": dataset_id,
        "query": query,
        "response": ans,
        "active_context": active_context
    }
