from typing import List, Dict, Any
from backend.analytics.analytics import get_dimension_breakdown
from backend.analytics.funnel import get_lead_funnel

def generate_automated_insights(dataset_id: str) -> List[Dict[str, str]]:
    insights = []
    
    # 1. Funnel Insights
    try:
        funnel = get_lead_funnel(dataset_id)
        if funnel.get("total_leads", 0) > 0:
            insights.append({
                "category": "Lead Conversion",
                "type": "positive" if funnel["admission_rate_pct"] > 3.0 else "neutral",
                "title": "Overall Admission Conversion Rate",
                "description": f"Across {funnel['total_leads']:,} total enquiries, {funnel['admissions']:,} confirmed admissions were recorded, achieving an overall lead-to-admission conversion rate of {funnel['admission_rate_pct']}%."
            })
            if funnel.get("prospectus_payments", 0) > 0:
                insights.append({
                    "category": "Funnel Efficiency",
                    "type": "positive",
                    "title": "Prospectus Payment Rate",
                    "description": f"{funnel['prospectus_payments']:,} leads completed prospectus payments ({funnel['payment_rate_pct']}% payment rate). Of those who paid for prospectus, {funnel['payment_to_admission_rate_pct']}% eventually finalized admission."
                })
    except Exception:
        pass
        
    # 2. State Performance Insights
    try:
        state_data = get_dimension_breakdown(dataset_id, "State", limit=5)
        if state_data:
            top_state = state_data[0]
            insights.append({
                "category": "Geographic Demand",
                "type": "highlight",
                "title": "Top Performing State",
                "description": f"The state of '{top_state['dimension_value']}' generated the highest volume with {top_state.get('leads', top_state.get('cy_leads', 0)):,} leads and {top_state.get('admissions', top_state.get('cy_admission', 0)):,} admissions."
            })
    except Exception:
        pass
        
    # 3. Source Insights
    try:
        source_data = get_dimension_breakdown(dataset_id, "MainSource", limit=5)
        if not source_data:
            source_data = get_dimension_breakdown(dataset_id, "MSSourcebi", limit=5)
            
        if source_data:
            top_source = source_data[0]
            insights.append({
                "category": "Marketing Acquisition",
                "type": "insight",
                "title": "Primary Lead Acquisition Channel",
                "description": f"Channel '{top_source['dimension_value']}' emerged as the top acquisition source with {top_source.get('leads', top_source.get('cy_leads', 0)):,} leads."
            })
    except Exception:
        pass
        
    # 4. Program Demand Insights
    try:
        prog_data = get_dimension_breakdown(dataset_id, "ProgramName", limit=5)
        if not prog_data:
            prog_data = get_dimension_breakdown(dataset_id, "Program Name (Short)", limit=5)
            
        if prog_data:
            top_prog = prog_data[0]
            insights.append({
                "category": "Academic Demand",
                "type": "positive",
                "title": "Highest Demand Academic Program",
                "description": f"The academic program '{top_prog['dimension_value']}' attracted the highest applicant interest with {top_prog.get('leads', top_prog.get('cy_leads', 0)):,} enquiries."
            })
    except Exception:
        pass
        
    return insights
