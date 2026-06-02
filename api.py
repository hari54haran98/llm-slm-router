from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import pandas as pd
from pathlib import Path
import router

app = FastAPI(
    title="LLM-SLM Router API",
    description="Smart router that sends simple questions to SLM and complex to LLM",
    version="1.0.0"
)


# Request/Response models
class QuestionRequest(BaseModel):
    question: str
    user_id: Optional[str] = "anonymous"


class RouteResponse(BaseModel):
    question: str
    category: str
    model_used: str
    model_type: str
    answer: str
    latency_ms: float
    estimated_cost_usd: float
    success: bool


@app.get("/")
def root():
    return {
        "message": "LLM-SLM Router API",
        "status": "active",
        "endpoints": ["/route", "/analytics", "/models"]
    }


@app.post("/route", response_model=RouteResponse)
def route_question(request: QuestionRequest):
    """Route a question to the best model (SLM for simple, LLM for complex)"""
    try:
        result = router.route_question(request.question)
        return RouteResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/analytics")
def get_analytics():
    """Get cost savings and usage analytics from request logs"""
    log_file = Path("request_logs.csv")

    if not log_file.exists():
        return {
            "total_requests": 0,
            "total_cost_usd": 0,
            "avg_latency_ms": 0,
            "cost_if_all_llm_usd": 0,
            "cost_savings_percent": 0,
            "by_model_type": {},
            "by_category": {}
        }

    df = pd.read_csv(log_file)

    # Calculate cost if all requests went to LLM (approximate)
    llm_estimated_cost = len(df) * 0.0005

    actual_cost = df['cost_usd'].sum() if 'cost_usd' in df.columns else 0

    savings = 0
    if llm_estimated_cost > 0:
        savings = ((llm_estimated_cost - actual_cost) / llm_estimated_cost) * 100

    # Get counts
    by_model_type = df.groupby('model_type').size().to_dict() if 'model_type' in df.columns else {}
    by_category = df.groupby('category').size().to_dict() if 'category' in df.columns else {}

    return {
        "total_requests": len(df),
        "total_cost_usd": round(actual_cost, 6),
        "avg_latency_ms": round(df['latency_ms'].mean(), 2) if len(df) > 0 else 0,
        "cost_if_all_llm_usd": round(llm_estimated_cost, 6),
        "cost_savings_percent": round(savings, 1),
        "by_model_type": by_model_type,
        "by_category": by_category
    }


@app.get("/models")
def list_models():
    """List all available models with their types and costs"""
    return router.MODEL_INFO


if __name__ == "__main__":
    import uvicorn

    print("🚀 Starting LLM-SLM Router API...")
    print("📍 API running at: http://localhost:8000")
    print("📊 Analytics at: http://localhost:8000/analytics")
    print("📚 Models at: http://localhost:8000/models")
    uvicorn.run(app, host="0.0.0.0", port=8000)