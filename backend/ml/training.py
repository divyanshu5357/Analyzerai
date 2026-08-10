import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
import xgboost as xgb
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix,
    r2_score, mean_squared_error, mean_absolute_error
)
import shap
from typing import Dict, Any

from backend.ml.target_detection import detect_ml_target
from backend.ml.preprocessing import prepare_ml_dataset

def train_and_evaluate_models(dataset_id: str) -> Dict[str, Any]:
    target_info = detect_ml_target(dataset_id)
    target_col = target_info.get("target_col")
    problem_type = target_info.get("problem_type", "Classification")
    
    if not target_col:
        return {"status": "error", "message": "No suitable target column found for ML training."}
        
    X, y, feature_names, encoders = prepare_ml_dataset(dataset_id, target_col)
    
    if len(X) < 50 or y.nunique() < 2:
        return {"status": "error", "message": "Insufficient data samples or target variance for ML."}
        
    # Safe train test split without stratify errors
    use_stratify = (problem_type == "Classification" and y.value_counts().min() >= 2)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y if use_stratify else None
    )
    
    results = {}
    best_model_name = None
    best_score = -999.0
    best_model_obj = None
    
    if problem_type == "Regression":
        models = {
            "Linear Regression": LinearRegression(),
            "Random Forest Regressor": RandomForestRegressor(n_estimators=50, max_depth=8, random_state=42),
            "XGBoost Regressor": xgb.XGBRegressor(n_estimators=50, max_depth=6, learning_rate=0.1, random_state=42)
        }
        
        for name, model in models.items():
            try:
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
                
                r2 = float(r2_score(y_test, y_pred))
                rmse = float(np.sqrt(mean_squared_error(y_test, y_pred)))
                mae = float(mean_absolute_error(y_test, y_pred))
                
                results[name] = {
                    "r2_score": round(r2, 4),
                    "rmse": round(rmse, 4),
                    "mae": round(mae, 4),
                    "accuracy": f"R2 = {round(r2, 2)}",
                    "f1_score": round(max(0, r2), 4),
                    "roc_auc": 0.0
                }
                
                if r2 > best_score:
                    best_score = r2
                    best_model_name = name
                    best_model_obj = model
            except Exception as e:
                results[name] = {"error": str(e)}
    else:
        models = {
            "Logistic Regression": LogisticRegression(max_iter=500, random_state=42),
            "Random Forest": RandomForestClassifier(n_estimators=50, max_depth=8, random_state=42),
            "XGBoost": xgb.XGBClassifier(n_estimators=50, max_depth=6, learning_rate=0.1, random_state=42, eval_metric='logloss')
        }
        
        for name, model in models.items():
            try:
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
                y_proba = model.predict_proba(X_test)[:, 1] if hasattr(model, "predict_proba") and len(np.unique(y_test)) == 2 else None
                
                acc = float(accuracy_score(y_test, y_pred))
                prec = float(precision_score(y_test, y_pred, average='weighted', zero_division=0))
                rec = float(recall_score(y_test, y_pred, average='weighted', zero_division=0))
                f1 = float(f1_score(y_test, y_pred, average='weighted', zero_division=0))
                auc = float(roc_auc_score(y_test, y_proba)) if y_proba is not None else 0.5
                cm = confusion_matrix(y_test, y_pred).tolist() if len(np.unique(y_test)) <= 10 else []
                
                results[name] = {
                    "accuracy": round(acc, 4),
                    "precision": round(prec, 4),
                    "recall": round(rec, 4),
                    "f1_score": round(f1, 4),
                    "roc_auc": round(auc, 4),
                    "confusion_matrix": cm
                }
                
                if f1 > best_score:
                    best_score = f1
                    best_model_name = name
                    best_model_obj = model
            except Exception as e:
                results[name] = {"error": str(e)}
                
    # Calculate SHAP feature importance
    shap_importance = []
    try:
        if best_model_obj is not None:
            explainer = shap.Explainer(best_model_obj, X_train.iloc[:200])
            shap_values = explainer(X_test.iloc[:100])
            vals = np.abs(shap_values.values).mean(axis=0)
            if vals.ndim > 1:
                vals = vals.mean(axis=1)
                
            fi_df = pd.DataFrame({'feature': feature_names, 'importance': vals}).sort_values(by='importance', ascending=False)
            shap_importance = fi_df.to_dict(orient="records")
    except Exception:
        if hasattr(best_model_obj, "feature_importances_"):
            fi_df = pd.DataFrame({'feature': feature_names, 'importance': best_model_obj.feature_importances_}).sort_values(by='importance', ascending=False)
            shap_importance = fi_df.to_dict(orient="records")
            
    return {
        "dataset_id": dataset_id,
        "target_column": target_col,
        "problem_type": problem_type,
        "task": target_info["task_description"],
        "model_results": results,
        "best_model": best_model_name or "Model Trained",
        "feature_names": feature_names,
        "shap_feature_importance": shap_importance[:10]
    }
