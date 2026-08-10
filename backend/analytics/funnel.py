import duckdb
from typing import Dict, Any
from backend.database import db_manager

def get_lead_funnel(dataset_id: str) -> Dict[str, Any]:
    table_name = f"cleaned_ds_{dataset_id.replace('-', '_')}"
    tables = db_manager.query("SHOW TABLES")['name'].tolist()
    if table_name not in tables:
        table_name = db_manager.get_table_name(dataset_id)
        
    cols = [c.lower() for c in db_manager.query(f"DESCRIBE SELECT * FROM {table_name}")['column_name'].tolist()]
    
    # Check if dataset is Dataset 2 format (has CY Leads, CY CUCET, CY Admission)
    if "cy leads" in cols and "cy admission" in cols:
        total_leads = int(db_manager.query(f"SELECT SUM(\"CY Leads\") FROM {table_name}").iloc[0, 0] or 0)
        cucet_apps = int(db_manager.query(f"SELECT SUM(\"CY CUCET\") FROM {table_name}").iloc[0, 0] or 0) if "cy cucet" in cols else 0
        admissions = int(db_manager.query(f"SELECT SUM(\"CY Admission\") FROM {table_name}").iloc[0, 0] or 0)
        
        cucet_rate = round((cucet_apps / max(1, total_leads)) * 100, 2)
        admission_rate = round((admissions / max(1, total_leads)) * 100, 2)
        cucet_to_adm_rate = round((admissions / max(1, cucet_apps)) * 100, 2) if cucet_apps > 0 else 0
        
        return {
            "dataset_id": dataset_id,
            "total_leads": total_leads,
            "prospectus_payments": cucet_apps,
            "admissions": admissions,
            "payment_rate_pct": cucet_rate,
            "admission_rate_pct": admission_rate,
            "payment_to_admission_rate_pct": cucet_to_adm_rate,
            "funnel_steps": [
                {"step": "Total Enquiries / Leads", "count": total_leads, "conversion_pct": 100.0},
                {"step": "CUCET Applications", "count": cucet_apps, "conversion_pct": cucet_rate},
                {"step": "Confirmed Admissions", "count": admissions, "conversion_pct": admission_rate}
            ]
        }
    else:
        # Dataset 1 format
        total_leads = db_manager.query(f"SELECT COUNT(*) FROM {table_name}").iloc[0, 0]
        
        payments = 0
        if "online prospectus payment on" in cols or "has_paid_prospectus" in cols:
            p_col = "\"Has_Paid_Prospectus\"" if "has_paid_prospectus" in cols else "\"Online Prospectus Payment On\""
            cond = f"{p_col} = 1" if "has_paid_prospectus" in cols else f"{p_col} IS NOT NULL AND TRIM(CAST({p_col} AS VARCHAR)) != ''"
            payments = db_manager.query(f"SELECT COUNT(*) FROM {table_name} WHERE {cond}").iloc[0, 0]
            
        admissions = 0
        if "admission date" in cols or "is_admitted" in cols:
            a_col = "\"Is_Admitted\"" if "is_admitted" in cols else "\"Admission Date\""
            cond = f"{a_col} = 1" if "is_admitted" in cols else f"{a_col} IS NOT NULL AND TRIM(CAST({a_col} AS VARCHAR)) != ''"
            admissions = db_manager.query(f"SELECT COUNT(*) FROM {table_name} WHERE {cond}").iloc[0, 0]
            
        payment_rate = round((payments / max(1, total_leads)) * 100, 2)
        admission_rate = round((admissions / max(1, total_leads)) * 100, 2)
        payment_to_admission_rate = round((admissions / max(1, payments)) * 100, 2) if payments > 0 else 0
        
        return {
            "dataset_id": dataset_id,
            "total_leads": int(total_leads),
            "prospectus_payments": int(payments),
            "admissions": int(admissions),
            "payment_rate_pct": payment_rate,
            "admission_rate_pct": admission_rate,
            "payment_to_admission_rate_pct": payment_to_admission_rate,
            "funnel_steps": [
                {"step": "Total Enquiries / Leads", "count": int(total_leads), "conversion_pct": 100.0},
                {"step": "Prospectus Payments", "count": int(payments), "conversion_pct": payment_rate},
                {"step": "Confirmed Admissions", "count": int(admissions), "conversion_pct": admission_rate}
            ]
        }
