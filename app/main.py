from app.schemas import CheckResult,CheckRecordOut
from app.services.monitor import check_api
from fastapi import FastAPI, Query
from app.database.crud import save_check, get_history
from app.database.db import SessionLocal, init_db
from app.services.analytics import load_checks, latency_stats, failure_rates
from app.ml.anomaly_detector import detect_anomalies
from app.ai.explainer  import explain
import asyncio
from typing import Annotated

init_db()

app = FastAPI(title = "API Doctor",
              description="An API monitoring and diagnostic tool",
              version = "1.0.0"
)

@app.get("/")
def home():
    return{
        "message": "Welcome to API Doctor",
        "status": "running"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }

@app.get("/check", response_model=CheckResult)
async def check(url: str):
    result = await check_api(url)
    with SessionLocal() as session:
        save_check(session,result)
    return result

@app.get("/history", response_model=list[CheckRecordOut])
def history(limit: Annotated[int, Query(ge=1, le=100)] = 20):
    with SessionLocal() as session:
        return get_history(session, limit)

@app.get("/stats")
def stats():
    with SessionLocal() as session:
        df = load_checks(session)
    return {
        "latency": latency_stats(df).to_dict(orient="records"),
        "failure_rates": failure_rates(df).to_dict(orient="records"),
    }

@app.get("/anomalies")
def check_anomalies():
    with SessionLocal() as session:
        df = load_checks(session)
    return{
        "anomalies" : detect_anomalies(df).to_dict(orient="records")
    }

@app.get("/explain")
async def explainer(url:str):
    result = await check_api(url)
    explanation = None
    if result["status"] not in ["up", "invalid_url"]:
        explanation = await asyncio.to_thread(explain, result)

    return {"result": result, "explanation": explanation}