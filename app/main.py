from app.schemas import CheckResult
from app.services.monitor import check_api
from fastapi import FastAPI

app = FastAPI(title = "API Doctor",
              description="An API monitering and diagnostic tool",
              version = "1.0.0"
)

@app.get("/")
def home():
    return{
        "message": "Welcome to API doctor",
        "status": "running"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }

@app.get("/check", response_model=CheckResult)
async def check(url: str):
    return await check_api(url)