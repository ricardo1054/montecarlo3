"""
FastAPI Backend - Financial Risk Simulator
This is a reference implementation. The actual API is served via Next.js at /app/api/simulate/route.ts
Kept here for reference and potential future use.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from monte_carlo import simulate_risk

app = FastAPI(
    title="Financial Risk Simulator",
    description="Monte Carlo simulation for financial risk analysis",
    version="1.0.0",
)


class SimulationRequest(BaseModel):
    """Request model for simulation"""
    current_price: float = Field(..., gt=0, description="Current asset price")
    volatility: float = Field(..., gt=0, description="Annual volatility in percentage")
    days: int = Field(..., gt=0, description="Number of trading days to project")
    num_simulations: int = Field(..., gt=0, le=10000, description="Number of Monte Carlo paths")


class SimulationResponse(BaseModel):
    """Response model for simulation results"""
    paths: list
    mean_path: list
    percentile_5: list
    percentile_95: list
    statistics: dict


@app.post("/simulate", response_model=SimulationResponse)
async def run_simulation(request: SimulationRequest):
    """
    Run Monte Carlo simulation for financial risk analysis.
    
    Returns statistics including Value at Risk (VaR) at 95% confidence level.
    """
    try:
        result = simulate_risk(
            current_price=request.current_price,
            volatility=request.volatility,
            days=request.days,
            num_simulations=request.num_simulations,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "service": "Financial Risk Simulator"}
